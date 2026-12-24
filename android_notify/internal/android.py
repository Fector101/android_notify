"""
Android related logic
"""
import time, os
import threading
import traceback

from .logger import logger
from ..config import get_notification_manager, on_android_platform, from_service_file, on_flet_app, \
    get_python_activity_context
from .permissions import has_notification_permission
from .java_classes import autoclass, BuildVersion, Uri, NotificationCompat, NotificationManagerCompat, \
    NotificationManager, Context, File, String
from .an_types import Importance
from .helper import JAVA_INT_RANGE


# Process-wide notification ID allocator.
# Prevents collisions when active tray IDs cannot be queried (API < 23),
# when IDs are reserved before posting (Notification()), and when sends race.
_id_lock = threading.RLock()
_reserved_ids = set()
_next_id = 1


def cancel_all_notifications():
    """
    Removes all app Notifications from tray
    """
    if on_android_platform():
        notification_manager = get_notification_manager()
        notification_manager.cancelAll()
    logger.info('Removed All Notifications.')


def cancel_notifications(notification_id):
    """
    Removes a Notification from tray
    :param notification_id: gotten form `Notification` id
    """
    if on_android_platform():
        notification_manager = get_notification_manager()
        notification_manager.cancel(notification_id)
    logger.info('Removed Notification.')


def dispatch_notification(notification_id, builder, passed_check=False):
    if on_flet_app() or passed_check or has_notification_permission():
        try:
            notification_manager = get_notification_manager()
            notification_manager.notify(notification_id, builder.build())
        except Exception as notify_error:
            logger.exception(notify_error)
    else:
        logger.warning('Permission not granted to send notifications')


def set_when(builder, secs_ago):
    """
    Sets the notification's timestamp to a specified number of seconds in the past.

    :param builder: Builder instance
    :param secs_ago : int or float
        The number of seconds ago the notification should appear to have been posted.
        For example, `60` means "1 minute ago", `3600` means "1 hour ago".

    """

    if not on_android_platform():
        return None

    ms = int((time.time() - secs_ago) * 1000)
    builder.setWhen(ms)
    builder.setShowWhen(True)

    logger.info(f"When set to {secs_ago} ago.")
    return None


def show_infinite_progressbar(builder):
    """
    Shows the infinite progressbar
    :param builder: Builder instance
    """

    if on_android_platform():
        builder.setProgress(0, 0, True)

    logger.info('Showing infinite progressbar.')


def remove_buttons(builder):
    """
    Removes all buttons
    """
    if on_android_platform():
        builder.mActions.clear()

    logger.info('Removed Notification Buttons.')


def _strip_audio_extension(res_sound_name):
    try:
        from pathlib import PurePosixPath
        p = PurePosixPath(res_sound_name)
        if p.suffix:
            stripped = p.stem
            logger.warning(
                f"res_sound_name '{res_sound_name}' includes a file extension. "
                f"Android raw resource URIs do not use extensions. "
                f"Stripping to '{stripped}'."
            )
            return stripped
    except Exception as e:
        logger.exception(f"Failed to strip extension from '{res_sound_name}': {e}")
    return res_sound_name


def get_sound_uri(res_sound_name):
    if not on_android_platform() or not res_sound_name:
        return None

    res_sound_name = _strip_audio_extension(res_sound_name)

    context = get_python_activity_context()
    package_name = context.getPackageName()
    return Uri.parse(f"android.resource://{package_name}/raw/{res_sound_name}")


def get_sound_uri_from_path(sound_path):
    if not on_android_platform() or not sound_path:
        return None

    if sound_path.startswith("content://") or sound_path.startswith("file://") or sound_path.startswith("android.resource://"):
        try:
            return Uri.parse(sound_path)
        except Exception as e:
            logger.exception(f"Error parsing sound URI: {sound_path}")
            return None

    # Resolve relative paths
    abs_path = os.path.abspath(sound_path)
    if not os.path.exists(abs_path):
        logger.warning(f"Sound file does not exist: {sound_path} (resolved to {abs_path})")
        return None

    # Check if the file is in private storage (contains /data/)
    if "/data/" in abs_path or not (abs_path.startswith("/storage") or abs_path.startswith("/sdcard")):
        try:
            context = get_python_activity_context()
            ext_files = context.getExternalFilesDir("Notifications")
            if ext_files:
                ext_files_path = ext_files.getAbsolutePath()
                dest_file = os.path.join(ext_files_path, os.path.basename(abs_path))

                # Copy if destination doesn't exist or is older than the source
                if not os.path.exists(dest_file) or os.path.getmtime(abs_path) > os.path.getmtime(dest_file):
                    import shutil
                    shutil.copy2(abs_path, dest_file)
                abs_path = dest_file
        except Exception as copy_error:
            logger.exception(f"Failed to copy private sound file {abs_path} to external files: {copy_error}")

    try:
        java_file = File(abs_path)
        return Uri.fromFile(java_file)
    except Exception as e:
        logger.exception(f"Error generating Uri from file path: {abs_path}")
        return None


def set_sound(builder, res_sound_name=None, sound_path=None):
    """
    Sets sound for devices less than android 8 (For 8+ use createChannel)
    :param builder: builder instance
    :param res_sound_name: audio file name (without .wav or .mp3) locate in res/raw/
    :param sound_path: local file path or uri string
    """

    if not on_android_platform():
        return None

    if BuildVersion.SDK_INT < 26:
        sound_uri = None
        if sound_path:
            sound_uri = get_sound_uri_from_path(sound_path)
        elif res_sound_name:
            sound_uri = get_sound_uri(res_sound_name)

        if sound_uri:
            try:
                builder.setSound(sound_uri)
                return True
            except Exception as failed_adding_sound_for_devices_below_android8:
                logger.exception(failed_adding_sound_for_devices_below_android8)
    return None


def get_android_importance(importance: Importance):
    """
    Returns Android Importance Values
    :param importance: ['urgent','high','medium','low','none']
    :return: Android equivalent int or empty str
    """
    if not on_android_platform():
        return None
    value = ''
    if importance == 'urgent':
        value = NotificationCompat.PRIORITY_HIGH if BuildVersion.SDK_INT <= 25 else NotificationManagerCompat.IMPORTANCE_HIGH
    elif importance == 'high':
        value = NotificationCompat.PRIORITY_DEFAULT if BuildVersion.SDK_INT <= 25 else NotificationManagerCompat.IMPORTANCE_DEFAULT
    elif importance == 'medium':
        value = NotificationCompat.PRIORITY_LOW if BuildVersion.SDK_INT <= 25 else NotificationManagerCompat.IMPORTANCE_LOW
    elif importance == 'low':
        value = NotificationCompat.PRIORITY_MIN if BuildVersion.SDK_INT <= 25 else NotificationManagerCompat.IMPORTANCE_MIN
    elif importance == 'none':
        value = '' if BuildVersion.SDK_INT <= 25 else NotificationManagerCompat.IMPORTANCE_NONE

    return value
    # side-note 'medium' = NotificationCompat.PRIORITY_LOW and 'low' = NotificationCompat.PRIORITY_MIN # weird but from docs


def do_not_disturb_on():
    if not on_android_platform():
        return None
    try:
        context = get_python_activity_context()
        nm = context.getSystemService(Context.NOTIFICATION_SERVICE)
        mode = nm.getCurrentInterruptionFilter()
        return mode != NotificationManager.INTERRUPTION_FILTER_ALL
    except Exception as error_getting_do_not_disturb_state:
        logger.exception(error_getting_do_not_disturb_state)


def force_vibrate(repeat=False):
    if not on_android_platform():
        return None

    context = get_python_activity_context()
    vibrator = context.getSystemService(Context.VIBRATOR_SERVICE)

    if vibrator is None or not vibrator.hasVibrator():
        logger.warning("No vibrator available")
        return None

    if do_not_disturb_on():
        logger.warning("Do not disturb is on")

    AudioAttributes = autoclass('android.media.AudioAttributes')
    AudioAttributesBuilder = autoclass('android.media.AudioAttributes$Builder')
    pattern = [0, 500]  # vibrate pattern for once trying to replicate regular notification vibration.

    if BuildVersion.SDK_INT >= 26:
        VibrationEffect = autoclass('android.os.VibrationEffect')
        effect = VibrationEffect.createWaveform(pattern, -1 if not repeat else 0)
        attributes_builder = AudioAttributesBuilder()
        attributes_builder.setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
        attributes_builder.setUsage(AudioAttributes.USAGE_ALARM)
        attributes = attributes_builder.build()
        vibrator.vibrate(effect, attributes)
        return None
    else:
        vibrator.vibrate(pattern, -1 if not repeat else 0)
        return None


def get_active_notification_ids(notification_manager=None) -> list:
    """
        Returns the IDS of all currently active notifications for your app.
        Android 6+
    """
    active_notification_ids = []
    if not on_android_platform():
        return active_notification_ids

    if BuildVersion.SDK_INT < 23:
        return active_notification_ids

    notification_manager = notification_manager or get_notification_manager()
    activeNotifications = notification_manager.getActiveNotifications()

    for status_bar_notification in activeNotifications:
        active_notification_ids.append(status_bar_notification.getId())

    return active_notification_ids


def get_unique_id(candidate_id: int = 1) -> int:
    """
    Reserve and return a notification ID that does not collide with active tray IDs
    or other IDs reserved in this process.
    """
    global _next_id
    if not on_android_platform():
        return candidate_id

    with _id_lock:
        ids_in_tray = set(get_active_notification_ids(notification_manager=get_notification_manager()))
        used_ids = ids_in_tray | _reserved_ids

        candidate = int(candidate_id) if isinstance(candidate_id, int) and candidate_id > 0 else 1
        if candidate >= JAVA_INT_RANGE:
            candidate = 1
        if candidate not in used_ids:
            _reserved_ids.add(candidate)
            _next_id = candidate + 1
            if _next_id >= JAVA_INT_RANGE:
                _next_id = 1
            return candidate

        notification_id = _next_id
        for _ in range(JAVA_INT_RANGE):
            if notification_id <= 0 or notification_id >= JAVA_INT_RANGE:
                notification_id = 1
            if notification_id not in used_ids:
                _reserved_ids.add(notification_id)
                _next_id = notification_id + 1
                return notification_id
            notification_id += 1

        # Extremely unlikely fallback.
        _reserved_ids.add(candidate)
        return candidate


def reserve_notification_id(notification_id: int) -> int:
    """Reserve an explicit ID without changing it.

    Explicit IDs are used to update an existing notification, so this must not
    redirect the caller to another ID like ``get_unique_id()`` does.
    """
    global _next_id
    try:
        candidate = int(notification_id)
    except (TypeError, ValueError):
        return notification_id

    with _id_lock:
        _reserved_ids.add(candidate)
        if 0 < candidate < JAVA_INT_RANGE and candidate >= _next_id:
            _next_id = candidate + 1
            if _next_id >= JAVA_INT_RANGE:
                _next_id = 1
    return notification_id


def to_str(string__):
    """
    Android ignore some python string value and I end up with parse errors
    This is also to make sure any weird issues are caught in python first, :) because I understand it better
    """
    value = str(string__) # for weird values
    return String(value)


def toast(text=None, duration_length_long=False):
    if not on_android_platform() or from_service_file() or text is None:
        print(f'Fallback toast - text: {text}, length_long: {duration_length_long}')
        return
    from android_notify.internal.java_classes import _LazyJavaClass
    _Toast = _LazyJavaClass("Toast", "android.widget.Toast")
    context = get_python_activity_context()
    duration = _Toast.LENGTH_LONG if duration_length_long else _Toast.LENGTH_SHORT
    toast_instance = _Toast.makeText(context, to_str(text), duration)
    toast_instance.show()

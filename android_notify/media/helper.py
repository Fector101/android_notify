import threading
import traceback

# from android_notify.media.music.helper import JAVA_CALLBACK_FILE_CONTENT

from android_notify.internal.logger import logger
from android_notify.config import on_android_platform, get_python_activity_context, get_package_name
from android_notify.widgets.images import get_img_absolute_path, get_bitmap_from_path, get_default_large_icon

if on_android_platform():
    import jnius.jnius
    from jnius import PythonJavaClass, java_method, autoclass
    from android_notify.internal.java_classes import _LazyJavaClass, Uri, BitmapFactory
    MediaMetadataRetriever = _LazyJavaClass("MediaMetadataRetriever",'android.media.MediaMetadataRetriever')
else:
    from android_notify.internal.facade import MediaMetadataRetriever, BitmapFactory, Uri
    PythonJavaClass = object
    java_method = lambda signature: (lambda func: func)  # Dummy decorator for non-Android platforms


def isMediaPlaying(media_controller_instance):
    """
    Checks if media state is equivalent to "play"
    """
    return media_controller_instance.state == "play"


def _controller_dispatches_events(instance) -> bool:
    """True when a controller can emit the Kivy events the notification binds to.

    A controller that is not a Kivy ``EventDispatcher`` (or that lacks ``state``
    and ``on_seek`` events) cannot drive the notification through bindings. Those
    controllers are updated by the MediaSessionListener callbacks and by an
    explicit ``MediaNotification.syncPlaybackState()`` call instead.
    """
    if not (hasattr(instance, "bind") and hasattr(instance, "dispatch")):
        return False
    try:
        # Kivy's EventDispatcher.events() only lists the declared __events__
        # (the "on_*" names). Property events such as "state" are NOT in the
        # event stack - they live in properties(). Check both, otherwise a
        # real EventDispatcher would look like it dispatches nothing.
        events = set(instance.events())
        props = set(instance.properties().keys())
    except Exception:
        return False
    return "state" in props and "on_seek" in events


def _sound_is_loaded(sound):
    """True if the sound's on_load has already fired (player is ready)."""
    if hasattr(sound,"_player_ready"): # _player_ready android notify custom loader
        return getattr(sound, "_player_ready", False)
    try:
        logger.debug(f'running kivy default soundLoader: {sound}')
        # Plain Kivy Sound: length is only available once loaded.
        return bool(getattr(sound, "length", 0))
    except Exception as error_getting_length_value:
        logger.error(error_getting_length_value)
        traceback.print_exc()
        return False


def _sync_notification_without_events(active_music_notification):
    """Refresh the notification after a transport button, for plain controllers.

    Controllers that dispatch ``state`` already update the notification from
    their own events (synchronously), so this is a no-op for them.
    """
    if active_music_notification is None:
        return
    bound = getattr(active_music_notification, "_bound_instance", None)
    if bound is None or _controller_dispatches_events(bound):
        return
    active_music_notification.syncPlaybackState()


# AndroidRunnable - run code on Android's main (UI) thread Android's MediaSession APIs MUST be created/accessed from
# the main/UI thread. This wraps a Python function in a java.lang.Runnable so it can be passed to Activity.runOnUiThread().
# TODO remove on Kivy new version release it exists in kivy/mobile/_platform/android.py and
#  is used in kivy/core/clipboard/clipboard_android.py
#  Test if this pattern also works for Flet if so then do not delete it
class AndroidRunnable(PythonJavaClass):
    __javainterfaces__ = ['java/lang/Runnable']
    __javacontext__ = 'app'

    def __init__(self, callback_func):
        super().__init__()
        self.callback_func = callback_func

    @java_method('()V')
    def run(self):
        try:
            self.callback_func()
        except Exception as error_running_callback:
            logger.error(error_running_callback)
            traceback.print_exc()


def _is_stale(owner, request_id):
    """Return True when artwork work belongs to an outdated or released notification.

    A request is stale when the notification has been released, or when a newer
    large-icon request has replaced this request_id.
    """
    return owner is not None and request_id is not None and (
        owner._released or request_id != owner._large_icon_request_id
    )


def _claim_artwork(owner, request_id):
    """Return True only when this request may still apply artwork."""
    if owner is None or request_id is None:
        return True
    lock = getattr(owner, "_artwork_lock", None)
    if lock is None:
        return not _is_stale(owner, request_id)
    with lock:
        return not _is_stale(owner, request_id)


def thread_getting_bitmap(img_path, builder, callback_func, owner=None, request_id=None):
    def target():
        try:
            if _is_stale(owner, request_id):
                return
            image_absolute_path = get_img_absolute_path(img_path)
            bitmap = get_bitmap_from_path(image_absolute_path)

            if not bitmap:
                logger.error("Failed getting bitmap from path")
                bitmap = get_default_large_icon()

            if not _claim_artwork(owner, request_id):
                return
            if bitmap:
                builder.setLargeIcon(bitmap)
            else:
                # Avoid leaving stale artwork when no image/fallback is available.
                try:
                    logger.warning("No bitmap setting NOne")
                    builder.setLargeIcon(None)
                except Exception as error_setting_none:
                    logger.error(f"Setting clearing bitmap map with None failed: {error_setting_none}")
            if callback_func:
                callback_func()  # refresh method
        except Exception as error_setting_large_icon:
            logger.error(f"Failed setting large icon: {error_setting_large_icon}")

    threading.Thread(target=target, daemon=True, name="android-notify-art-image").start()


def thread_getting_bitmap_from_audio_file(music_source, builder, callback_func, owner=None, request_id=None):
    def target():
        bitmap = None
        retriever = None
        try:
            if _is_stale(owner, request_id):
                return
            context = get_python_activity_context()
            retriever = MediaMetadataRetriever()
            if str(music_source).startswith("content://"):
                retriever.setDataSource(context, Uri.parse(music_source))
            else:
                retriever.setDataSource(music_source)
            art_bytes = retriever.getEmbeddedPicture()
            if art_bytes:
                bitmap = BitmapFactory.decodeByteArray(art_bytes, 0, len(art_bytes))
        except Exception as error_getting_art_bytes:
            logger.exception(error_getting_art_bytes)
            traceback.print_exc()
        finally:
            if retriever is not None:
                try:
                    retriever.release()
                except Exception:
                    pass

        try:
            if bitmap is None:
                bitmap = get_default_large_icon()
            if not _claim_artwork(owner, request_id):
                return
            if bitmap is not None:
                builder.setLargeIcon(bitmap)
            else:
                # Avoid leaving stale artwork when no image/fallback is available.
                try:
                    builder.setLargeIcon(None)
                except Exception:
                    pass
            if callback_func:
                callback_func()  # refresh method
        except Exception as error_setting_large_img_to_builder:
            logger.error(f"Failed setting large icon: {error_setting_large_img_to_builder}")

    threading.Thread(target=target, daemon=True, name="android-notify-art-audio").start()


MUSIC_BRIDGE_PACKAGE = "org.android_notify.music"
JAVA_FILE_NAME = "MediaSessionCallback"
MEDIA_BUTTON_RECEIVER_NAME = f"{JAVA_FILE_NAME}$MediaButtonReceiver"
MEDIA_BRIDGE_VERSION = "1.0.2"


def get_media_session_callback_class():
    gradle_dep_bridge_class = f'{MUSIC_BRIDGE_PACKAGE}.{JAVA_FILE_NAME}'
    legacy_bridge_class = f'{get_package_name()}.{JAVA_FILE_NAME}'


    # bridge_interface_class depends on MediaSessionCallback
    data_dict = {
        "MediaSessionCallback": None,
        "bridge_interface_class": None
    }
    def is_class_not_found_error(e):
        return e.classname == 'java.lang.ClassNotFoundException'

    def fetch_legacy_bridge():
        # Fall back to the legacy android.add_src layout {app_package}.MediaSessionCallback
        # (copy-pasted Java file). New setups should use the Maven artifact instead.
        try:
            _media_session_callback = autoclass(legacy_bridge_class)
            _bridge_interface_class = f'{get_package_name().replace(".", "/")}/{JAVA_FILE_NAME}$MediaSessionListener'
            data_dict["MediaSessionCallback"] = _media_session_callback
            data_dict["bridge_interface_class"] = _bridge_interface_class
            logger.warning(f"Bridge not found at '{gradle_dep_bridge_class}', fell back to legacy: {legacy_bridge_class}")
        except jnius.jnius.JavaException as e_:
            if not is_class_not_found_error(e_):
                logger.error("Error getting legacy bridge class")

    try:
        media_session_callback = autoclass(gradle_dep_bridge_class)
        bridge_interface_class = f'{MUSIC_BRIDGE_PACKAGE.replace(".", "/")}/{JAVA_FILE_NAME}$MediaSessionListener'
        data_dict["MediaSessionCallback"] = media_session_callback
        data_dict["bridge_interface_class"] = bridge_interface_class
        logger.info(f"Successfully loaded MediaSessionCallback: {gradle_dep_bridge_class}")
    except jnius.jnius.JavaException as e:
        if is_class_not_found_error(e):
            fetch_legacy_bridge()
        else:
            logger.error(f"Error getting 'android.gradle_dependencies' bridge class")

    if not data_dict["MediaSessionCallback"]:
        logger.error(
            "Couldn't find the media bridge anywhere. Add "
            "android-notify-music-bridge to buildozer.spec "
            f"android.gradle_dependencies = "
            f"io.github.fector101:android-notify-music-bridge:{MEDIA_BRIDGE_VERSION}"
            # "or add the legacy src/MediaSessionCallback.java "
        )
        # logger.info(JAVA_CALLBACK_FILE_CONTENT)

    return data_dict


def get_media_button_receiver_class():
    MediaButtonReceiver = None
    try:
        MediaButtonReceiver = autoclass(f'{MUSIC_BRIDGE_PACKAGE}.{MEDIA_BUTTON_RECEIVER_NAME}')
        logger.info("Successfully loaded media button receiver")
    except jnius.jnius.JavaException as e:
        logger.error(
            "Media button receiver is unavailable; update android-notify-music-bridge "
            f"to {MEDIA_BRIDGE_VERSION} or newer for Android 12 or below notification controls: %s",
            e,
        )
    return MediaButtonReceiver


def get_media_action_drawable():
    MediaActionDrawable = None
    try:
        MediaActionDrawable = autoclass(f'{MUSIC_BRIDGE_PACKAGE}.R$drawable')
        logger.info("Loaded custom media action icons from the bridge")
    except jnius.jnius.JavaException as e:
        logger.warning(
            "Custom media action icons are unavailable; update android-notify-music-bridge "
            f"to {MEDIA_BRIDGE_VERSION} or newer: %s",
            e,
        )
    return MediaActionDrawable


#
# from functools import lru_cache
#
# @lru_cache(maxsize=1)
# def get_mActivity():
#     try:
#         from android import mActivity  # type: ignore
#         return mActivity
#     except (ModuleNotFoundError, ImportError):
#         print("Failed to load mActivity")
#         return None
#
# def __load_thread_class(class_name):
#     # Find the app's generated service class via the app class loader so this
#     # works from background threads (JNI FindClass cannot see app dex classes
#     # on natively-attached threads). Avoids autoclass()'s slow full-hierarchy
#     # reflection and sidesteps pyjnius 1.7.0's corrupted Class.getMethod /
#     # forName signatures.
#     mActivity = get_mActivity()
#     class_loader = mActivity.getClass().getClassLoader()
#     return class_loader.loadClass(class_name)
#
#

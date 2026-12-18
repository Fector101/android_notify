import threading
import traceback


from android_notify.internal.logger import logger
from android_notify.config import on_android_platform, get_python_activity_context
from android_notify.widgets.images import get_img_absolute_path, get_bitmap_from_path, get_default_large_icon

if on_android_platform():
    from jnius import PythonJavaClass, java_method
    from android_notify.internal.java_classes import _LazyJavaClass, Uri, BitmapFactory
    MediaMetadataRetriever = _LazyJavaClass("MediaMetadataRetriever",'android.media.MediaMetadataRetriever')
else:
    from android_notify.internal.facade import (
        MediaMetadataRetriever,
    )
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


def thread_getting_bitmap(img_path, builder, callback_func):
    def target():
        image_absolute_path = get_img_absolute_path(img_path)
        bitmap = get_bitmap_from_path(image_absolute_path)

        if not bitmap:
            logger.error("Failed getting bitmap from path")
            bitmap = get_default_large_icon()

        if bitmap:
            try:
                builder.setLargeIcon(bitmap)
            except Exception as error_setting_large_icon:
                logger.error(f"Failed setting large icon: {error_setting_large_icon}")
        callback_func() # refresh method

    threading.Thread(target=target, args=()).start()


def thread_getting_bitmap_from_audio_file(music_source, builder, callback_func):
    def target():
        bitmap = None
        try:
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
        try:
            if bitmap is None:
                # No embedded picture: use default app icon
                bitmap = get_default_large_icon()
            if bitmap is not None:
                builder.setLargeIcon(bitmap)
        except Exception as error_setting_large_img_to_builder:
            logger.error(f"Failed setting large icon: {error_setting_large_img_to_builder}")

        callback_func() # refresh method

    threading.Thread(target=target, args=()).start()

# this implementation of media notification is the safest, tested on android 12 and 15 with no androidx

import os
os.environ["ANDROID_NOTIFY_NO_ANDROIDX"] = "1"


import traceback
from typing import Optional

from android_notify.internal.logger import logger
from android_notify.config import on_android_platform, get_python_activity_context, get_package_name, \
    get_notification_manager, on_flet_app, from_service_file
from android_notify.internal.java_classes import autoclass, cast,Intent, PendingIntent, BuildVersion, String, BitmapFactory, Uri
from android_notify.internal.android import get_unique_id
from android_notify.internal.intents import add_intent_to_open_app
from android_notify.internal.channels import create_channel
from android_notify.internal.foreground_service import promote_service_to_foreground

from android_notify.widgets.images import find_and_set_default_icon, get_img_absolute_path, get_bitmap_from_path, get_default_large_icon
from android_notify.widgets.texts import set_title, set_message

from android_notify.media.music.helper import JAVA_CALLBACK_FILE_CONTENT


JAVA_FILE_NAME = "MediaSessionCallback"
MEDIA_BUTTON_RECEIVER_NAME = f'{JAVA_FILE_NAME}$MediaButtonReceiver'
MEDIA_BRIDGE_VERSION = "1.0.2"
# The bridge ships pre-compiled in a fixed package (io.github.fector101:android-notify-music-bridge)
# so users never have to copy or edit Java.
# `bridge_interface_class` matches the nested interface embedded in that Java class.
MUSIC_BRIDGE_PACKAGE = "org.android_notify.music"
bridge_interface_class = f'{MUSIC_BRIDGE_PACKAGE.replace(".", "/")}/{JAVA_FILE_NAME}$MediaSessionListener'

if on_android_platform():
    import jnius.jnius
    from jnius import PythonJavaClass, java_method
    NotificationCompatBuilder = autoclass('android.app.Notification$Builder')
    R_drawable = autoclass('android.R$drawable')
    ActionBuilder = autoclass('android.app.Notification$Action$Builder')
    KeyEvent = autoclass('android.view.KeyEvent')
    MediaSession = autoclass('android.media.session.MediaSession')
    PlaybackState = autoclass('android.media.session.PlaybackState')
    PlaybackStateBuilder = autoclass('android.media.session.PlaybackState$Builder')
    MediaMetadata = autoclass('android.media.MediaMetadata')
    MediaMetadataBuilder = autoclass('android.media.MediaMetadata$Builder')
    MediaStyle = autoclass('android.app.Notification$MediaStyle')
    Handler = autoclass('android.os.Handler')
    Looper = autoclass('android.os.Looper')
    IntentFilter = autoclass('android.content.IntentFilter')
    MediaMetadataRetriever = autoclass('android.media.MediaMetadataRetriever')

    java_bridge_class = f'{MUSIC_BRIDGE_PACKAGE}.{JAVA_FILE_NAME}'
    try:
        MediaSessionCallback = autoclass(java_bridge_class)
        logger.info(f"Successfully loaded MediaSessionCallback: {java_bridge_class}")
    except jnius.jnius.JavaException as e:
        MediaSessionCallback = None
        if e.classname == 'java.lang.ClassNotFoundException':
            # Fall back to the legacy android.add_src layout {app_package}.MediaSessionCallback
            # (copy-pasted Java file). New setups should use the Maven artifact instead.
            legacy_bridge_class = f'{get_package_name()}.{JAVA_FILE_NAME}'
            if legacy_bridge_class != java_bridge_class:
                try:
                    MediaSessionCallback = autoclass(legacy_bridge_class)
                    bridge_interface_class = f'{get_package_name().replace(".", "/")}/{JAVA_FILE_NAME}$MediaSessionListener'
                    logger.warning(f"Bridge not found at '{java_bridge_class}', fell back to legacy: {legacy_bridge_class}")
                except jnius.jnius.JavaException:
                    logger.error(
                        "Couldn't find the media bridge anywhere. Add "
                        "android-notify-music-bridge to buildozer.spec "
                        f"android.gradle_dependencies = "
                        f"io.github.fector101:android-notify-music-bridge:{MEDIA_BRIDGE_VERSION}"
                    )
                    logger.info(JAVA_CALLBACK_FILE_CONTENT)
            else:
                logger.error("Media bridge missing: add android-notify-music-bridge to android.gradle_dependencies "
                             "(see docs/media-notifications.html), or add the legacy src/MediaSessionCallback.java "
                             "via android.add_src.")
                logger.info(JAVA_CALLBACK_FILE_CONTENT)
        else:
            logger.error(e)
            traceback.print_exc()

    try:
        MediaButtonReceiver = autoclass(f'{MUSIC_BRIDGE_PACKAGE}.{MEDIA_BUTTON_RECEIVER_NAME}')
        logger.info("Successfully loaded media button receiver")
    except jnius.jnius.JavaException as e:
        MediaButtonReceiver = None
        logger.error(
            "Media button receiver is unavailable; update android-notify-music-bridge "
            f"to {MEDIA_BRIDGE_VERSION} or newer for Android 12 or below notification controls: %s",
            e,
        )
    try:
        MediaActionDrawable = autoclass(f'{MUSIC_BRIDGE_PACKAGE}.R$drawable')
        logger.info("Loaded custom media action icons from the bridge")
    except jnius.jnius.JavaException as e:
        MediaActionDrawable = None
        logger.warning(
            "Custom media action icons are unavailable; update android-notify-music-bridge "
            f"to {MEDIA_BRIDGE_VERSION} or newer: %s",
            e,
        )
else:
    from android_notify.internal.facade import (
        NotificationCompatBuilder, R_drawable, MediaActionDrawable,
        ActionBuilder, KeyEvent, MediaSessionCallback,
        MediaSession,
        PlaybackState,
        PlaybackStateBuilder,
        MediaMetadata,
        MediaMetadataBuilder,
        MediaStyle,
        MediaMetadataRetriever,
    )
    Handler = None
    Looper = None
    IntentFilter = None
    MediaButtonReceiver = None
    PythonJavaClass = object
    java_method = lambda signature: (lambda func: func)  # Dummy decorator for non-Android platforms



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


_active_music_notification: Optional["MediaNotification"] = None
class MediaSessionListener(PythonJavaClass):
    __javainterfaces__ = [
        bridge_interface_class
        # org/android_notify/music/MediaSessionCallback$MediaSessionListener
    ]
    __javacontext__ = 'app'

    def __init__(self, play_music=None, pause_music=None, seek_music=None, next_music=None, prev_music=None):
        super().__init__()
        self.play_music = play_music
        self.pause_music = pause_music
        self.seek_music = seek_music
        self.next_music = next_music
        self.prev_music = prev_music

    @java_method('()V')
    def onPlay(self):
        logger.debug("nEventListener - PLAY EVENT RECEIVED")
        if self.play_music:
            self.play_music()
            _sync_notification_without_events()
        else:
            logger.error("No play music callback was found")

    @java_method('()V')
    def onPause(self):
        logger.debug("nEventListener - PAUSE EVENT RECEIVED")
        if self.pause_music:
            self.pause_music()
            _sync_notification_without_events()
        else:
            logger.error("No pause music callback was found")

    @java_method('(J)V')
    def onSeekTo(self, pos):
        logger.debug(f"nEventListener - SEEK EVENT RECEIVED: {pos}")
        if self.seek_music:
            self.seek_music(pos / 1000.0)
            if _active_music_notification is not None:
                # Sync MediaSession immediately after seek to update system position anchor
                _active_music_notification.syncMediaSession()
        else:
            logger.error("No seek music callback was found")

    @java_method('()V')
    def onSkipToNext(self):
        logger.debug("nEventListener -SKIP NEXT EVENT RECEIVED")
        if self.next_music:
            self.next_music()
        else:
            logger.warning("No next music callback was found")

    @java_method('()V')
    def onSkipToPrevious(self):
        logger.debug("nEventListener -SKIP PREV EVENT RECEIVED")
        if self.prev_music:
            self.prev_music()
        else:
            logger.warning("No prev music callback was found")


def _sync_notification_without_events():
    """Refresh the notification after a transport button, for plain controllers.

    Controllers that dispatch ``state`` already update the notification from
    their own events (synchronously), so this is a no-op for them.
    """
    if _active_music_notification is None:
        return
    bound = getattr(_active_music_notification, "_bound_instance", None)
    if bound is None or _controller_dispatches_events(bound):
        return
    _active_music_notification.syncPlaybackState()


# Users media_controller_instance needs to fulfill, This my current easiest idea for an interface in python
class IMediaController:
    def __init__(self,media_controller_instance):
        self.instance = media_controller_instance

    @property
    def source(self):
        """
        This returns the current media source path
        """
        if not hasattr(self.instance, 'source'):
            logger.error(f"No source attribute was found in {self.instance}")
            return None
        return self.instance.source

    def play(self):
        """
        To play audio/video.
        """
        if not hasattr(self.instance, 'play'):
            logger.error(f"No play method was found in {self.instance}")
            return

        if self.state == "pause" and callable(getattr(self.instance, "resume", None)):
            # if a sound is paused in Kivy3
            # and play is called instead of resume the song snaps to seek = 0 because stop is called
            # (kivy.play() while state = "pause") == kivy.stop() -> seek resets -> plays from beginning
            self.instance.resume()
            return

        self.instance.play()

    def pause(self):
        """
        To pause audio/video.
        """
        if not hasattr(self.instance, 'pause'):
            logger.error(f"No pause method was found in {self.instance}")
            return
        self.instance.pause()

    def seek(self, pos:float):
        """
        pos: is the seconds to change current playing position of media
        """
        if not hasattr(self.instance, 'seek'):
            logger.error(f"No seek method was found in {self.instance}")
            return
        self.instance.seek(pos)

    def get_pos(self) -> float:
        """
        This returns the current media position in seconds
        """
        if not hasattr(self.instance, 'get_pos'):
            logger.error(f"No get_pos method was found in {self.instance}")
            return 0
        return self.instance.get_pos()

    @property
    def length(self) -> float:
        """
        This returns the current media length in seconds
        """
        # Read the getter exactly once: hasattr() would call it too, doubling
        # the work (and any side effects/logging) of every access.
        try:
            return self.instance.length
        except AttributeError:
            logger.error(f"No length property was found in {self.instance}")
            return 0

    @property
    def state(self) -> str:
        """
        This returns the current media length in seconds
        """
        if not hasattr(self.instance, 'state'):
            logger.error(f"No state property was found in {self.instance}")
            return ''
        return self.instance.state


class MediaNotification:
    _instance = None
    listener = None  # MediaSessionListener
    _released = False
    _setup_handler = None
    _setup_runnable = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, mediaController, on_next=None, on_previous = None):
        if getattr(self, "_initialized", False):
            # MediaNotification is a singleton, but it can be constructed again
            # for a new track. Refresh the controller (without double-binding),
            # keep the skip callbacks in sync with the MediaSession listener and
            # force a rebuild for the new track.
            self.already_built = False
            self.setMediaController(mediaController)
            self.setNext(on_next)
            self.setPrev(on_previous)
            return

        self.mediaController = None  # In kivy media_controller instance can be SoundLoader

        self.already_built = False
        self._build_pending = False
        global _active_music_notification
        _active_music_notification = self

        # self._update_interval = None
        self._artist = None
        self._title = None
        self._media_style = None

        self.on_next = on_next
        self.on_previous = on_previous

        self.channel_id = "media_channel"
        self.channel_name = "Media"
        self.notification_id = get_unique_id()

        self.context = None
        self.callback = None
        # for action buttons & auto seek updates on notification, speakers and lock-screen control.
        self.session = None
        # Receiver registered at runtime when running inside a service
        self._service_receiver = None
        self._released = False
        self._setup_handler = None
        self._setup_runnable = None

        self.setMediaController(mediaController)
        if on_android_platform():
            self.context = get_python_activity_context()
            self.builder = NotificationCompatBuilder(self.context, self.channel_id)
            try:
                # Run init on Android's main thread. A service has no runOnUiThread(),
                # so post to the main Looper, which works in both processes.
                # Keep references so the runnable/handler aren't garbage collected and
                # so release() can cancel a pending setup.
                self._setup_runnable = AndroidRunnable(self.__setup_media_session)
                self._setup_handler = Handler(Looper.getMainLooper())
                self._setup_handler.post(self._setup_runnable)
            except Exception as error_setting_controls:
                logger.error(error_setting_controls)
                traceback.print_exc()
        self._initialized = True

    def __setup_media_session(self):
        """
        Initialized Media Session and Sets it's callbacks
        :return:
        """
        if self._released:
            return
        logger.debug("Initializing MediaSession explicitly on Native Android UI Thread...")

        # MediaSession: the central hub for media control.
        # Flag 1 = FLAG_HANDLES_TRANSPORT_CONTROLS
        # Flag 2 = FLAG_HANDLES_MEDIA_BUTTONS
        self.session = MediaSession(self.context, get_package_name()+".MusicSession")
        self.session.setFlags(1 | 2)
        self.session.setActive(True)

        # Wire the Java callback (MediaSessionCallback) to the Python MediaSessionListener
        if MediaSessionCallback:
            self.listener = MediaSessionListener()
            self.listener.play_music = self.mediaController.play
            self.listener.pause_music = self.mediaController.pause
            self.listener.seek_music = self.mediaController.seek

            self.listener.next_music = self.on_next
            self.listener.prev_music = self.on_previous

            self.callback = MediaSessionCallback(self.listener)
            self.session.setCallback(self.callback)
            if MediaButtonReceiver is not None:
                MediaButtonReceiver.setListener(self.listener)
                if from_service_file():
                    self.__register_service_receiver()
            logger.debug("MediaSession initialization and callback setup complete!")
        else: # Pyroid3 and Flet
            logger.error("Media bridge is unavailable, media buttons will be inert. Add android-notify-music-bridge to "
                         "android.gradle_dependencies (see docs/media-notifications.html).")
        create_channel( name=self.channel_name, id__=self.channel_id, importance="medium")

        # If a build was deferred while the MediaSession was being created,
        # finish it now that the session exists.
        if not self._released and self._build_pending and self.mediaController is not None:
            self._build_if_media_session_setup_is_done()

    def __register_service_receiver(self):
        """Receive notification button taps inside the service process.

        A manifest receiver runs in the app's main process, where the listener
        set by the service doesn't exist.
        """
        if (
            MediaButtonReceiver is None
            or self._service_receiver is not None
            or self._released
            or self.context is None
        ):
            return
        receiver = MediaButtonReceiver()
        intent_filter = IntentFilter(Intent.ACTION_MEDIA_BUTTON)
        try:
            if BuildVersion.SDK_INT >= 33:
                # 4 = Context.RECEIVER_NOT_EXPORTED
                self.context.registerReceiver(receiver, intent_filter, 4)
            else:
                # RECEIVER_NOT_EXPORTED is unavailable before API 33. Registering is
                # still required for service-process button delivery on Android 12/12L.
                # The exposure is limited by only registering in service mode and by sending
                # package-scoped PendingIntents to this app.
                self.context.registerReceiver(receiver, intent_filter)
        except Exception as error_registering_receiver:
            logger.error(f"Failed to register service media-button receiver: {error_registering_receiver}")
            return
        self._service_receiver = receiver

    def __create_media_button_intent(self, key_code):
        """Creates a PendingIntent for a notification action button.
        """
        if not self.context:
            return None
        use_service_receiver = (
            from_service_file() and self._service_receiver is not None
        )
        if MediaButtonReceiver is None or use_service_receiver:
            # Package-scoped implicit broadcast. Used when the bridge receiver class
            # is unavailable (Android 12- routing workaround) or when a service
            # registered its own non-exported dynamic receiver in this process.
            intent = Intent(Intent.ACTION_MEDIA_BUTTON)
            intent.setPackage(self.context.getPackageName())
        else:
            # Each button (prev, play/pause, next) sends a broadcast with a
            # KeyEvent matching the desired action. MediaStyle.setMediaSession()
            # routes the tap through MediaSession.Callback instead.
            intent = Intent(self.context, MediaButtonReceiver)
            intent.setAction(Intent.ACTION_MEDIA_BUTTON)

        event = KeyEvent(KeyEvent.ACTION_DOWN, key_code)
        parcelable_event = cast('android.os.Parcelable', event)
        intent.putExtra(Intent.EXTRA_KEY_EVENT, parcelable_event)

        flag = PendingIntent.FLAG_IMMUTABLE if BuildVersion.SDK_INT >= 23 else 0
        return PendingIntent.getBroadcast(self.context, key_code, intent, flag | PendingIntent.FLAG_UPDATE_CURRENT)

    def _format_buttons(self):
        # Use bridge-owned solid icons so Android versions render controls alike.
        # Prev/next are only added when a self.on_next and/or self.on_previous exists.
        is_playing = isMediaPlaying(self.mediaController)
        play_or_pause_text = "Pause" if is_playing else "Play"
        play_pause_code = KeyEvent.KEYCODE_MEDIA_PAUSE if is_playing else KeyEvent.KEYCODE_MEDIA_PLAY

        action_intents = []
        icon_drawables = MediaActionDrawable or R_drawable
        if self.on_previous:
            action_intents.append(
                (
                    getattr(icon_drawables, "an_media_previous", R_drawable.ic_media_previous),
                    String("Previous"),
                    KeyEvent.KEYCODE_MEDIA_PREVIOUS,
                )
            )
        action_intents.append(
            (
                getattr(
                    icon_drawables,
                    "an_media_pause" if is_playing else "an_media_play",
                    R_drawable.ic_media_pause if is_playing else R_drawable.ic_media_play,
                ),
                String(play_or_pause_text),
                play_pause_code,
            )
        )
        if self.on_next:
            action_intents.append(
                (
                    getattr(icon_drawables, "an_media_next", R_drawable.ic_media_next),
                    String("Next"),
                    KeyEvent.KEYCODE_MEDIA_NEXT,
                )
            )

        actions = [
            ActionBuilder(icon, title, self.__create_media_button_intent(key_code)).build()
            for icon, title, key_code in action_intents
        ]

        self.builder.mActions.clear()

        for action in actions:
            self.builder.addAction(action)

    def _parse_state(self, _, state):  # _ is loader_instance
        logger.debug(f'sound load state changed: {state}')
        if not self.already_built:
            logger.error("Not built but trying play or pause")
            return None

        if state == 'play':
            self._showPauseIcon()
        elif state in ('pause', 'stop'):
            self._showPlayIcon()
        return None

    def _build_if_media_session_setup_is_done(self,*args):
        """Build the notification now, or defer once the MediaSession exists.

        _build_notification bails out when the MediaSession isn't created yet;
        queue the build so __setup_media_session retries it as soon as the
        session is ready.
        """
        if self.session is not None:
            if self.mediaController:
                is_playing = isMediaPlaying(self.mediaController)
            else:
                logger.error("No media controller available, notification not built.")
                return
            self._build_notification(is_playing=is_playing)
        else:
            self._build_pending = True

    def setMediaController(self, sound_load_instance: object) -> None:
        previously_bound = getattr(self, "_bound_instance", None)
        # Kivy SoundLoader is a singleton, so re-loading a track hands back the
        # same object. Re-binding it would stack duplicate handlers; skip the
        # bind/unbind dance unless the controller instance actually changed.
        if previously_bound is not None and previously_bound is not sound_load_instance:
            if _controller_dispatches_events(previously_bound):
                try:
                    previously_bound.unbind(
                        state=self._parse_state,
                        on_load=self._build_if_media_session_setup_is_done,
                        on_seek=self.syncMediaSession
                    )
                except Exception as failed_to_unbind_old_controller:
                    logger.error(failed_to_unbind_old_controller)
                    traceback.print_exc()

        self._bound_instance = sound_load_instance
        self.mediaController = IMediaController(sound_load_instance)
        # Only wire Kivy events when the controller actually emits them. Plain
        # controllers (not a Kivy EventDispatcher, or missing state/on_seek) are
        # driven by the MediaSessionListener callbacks and syncPlaybackState().
        if not on_flet_app() and previously_bound is not sound_load_instance:
            if _controller_dispatches_events(sound_load_instance):
                try:
                    self.mediaController.instance.bind(
                        state=self._parse_state,
                        on_load=self._build_if_media_session_setup_is_done,
                        on_seek=self.syncMediaSession
                    )
                except Exception as failed_to_bind_to_value:
                    logger.error(failed_to_bind_to_value)
                    traceback.print_exc()
            else:
                logger.debug(
                    f"{type(sound_load_instance).__name__} does not dispatch state/on_seek; "
                    "the notification will rely on transport callbacks and syncPlaybackState()."
                )

        # A changed controller means the MediaSession listener still points its
        # play/pause/seek callbacks at the old adapter - move them over.
        if self.listener is not None:
            self.listener.play_music = self.mediaController.play
            self.listener.pause_music = self.mediaController.pause
            self.listener.seek_music = self.mediaController.seek

        # If the sound was already loaded when we bound to it, it's on_load
        # has already fired and will never fire again - build now instead.
        # Or synchronous kivy SoundLoader
        if not self.already_built and _sound_is_loaded(sound_load_instance):
            self._build_if_media_session_setup_is_done()

    def _apply_now_playing(self):
        """Write the current title/artist/artwork into the builder and session.

        Shared by the full ``_build_notification`` and by ``refresh()``, so a
        track change on an already-built notification still updates even when
        the controller never re-dispatches ``on_load`` (plain controllers).
        Also refreshes the MediaSession metadata (title/artist/duration) so the
        system UI / lock screen stays in sync.
        """
        text = (self._title, self._artist)
        if text != getattr(self, "_applied_text", None):
            set_title(builder=self.builder, title=self._title)
            set_message(builder=self.builder, message=self._artist)
            self._applied_text = text
        self.setLargeIcon(music_path=self.mediaController.source)
        # Attach metadata (title, artist, duration) to the MediaSession
        # so the system UI can display it
        length_of_song = self.mediaController.length or 0
        metadata = (
            MediaMetadataBuilder()
            .putString(MediaMetadata.METADATA_KEY_TITLE, String(self._title))
            .putString(MediaMetadata.METADATA_KEY_ARTIST, String(self._artist))
            .putLong(MediaMetadata.METADATA_KEY_DURATION, int(length_of_song * 1000))
            .build()
        )
        self.session.setMetadata(metadata)

    def _build_notification(self, is_playing): # 0.985759973526001
        """Fully builds and dispatches the media notification.

        This is a "heavy" operation - it rebuilds the entire notification
        including icons and actions. Called only on state changes
        (play/pause/seek/next/prev) to avoid flickering during seekbar drags.
        """
        logger.debug("running build....")

        if self.session is None:
            logger.error("MediaSession not initialized.")
            return

        length_of_song = self.mediaController.length
        song_position = self.mediaController.get_pos()

        logger.debug(f"Title: {self._title}, Artist: {self._artist}, Duration: {length_of_song}, song_position: {song_position}")

        self._apply_now_playing()
        find_and_set_default_icon(self.builder)
        self.builder.setOngoing(is_playing)
        self.builder.setVisibility(1)# NotificationCompat.VISIBILITY_PUBLIC = 1 (show content on lock screen)
        add_intent_to_open_app(self.builder,notification_id=self.notification_id,_ignore_data=True,notification_title="",action_name="",data_object=None) #0.7054705619812012
        self._format_buttons()

        # MediaStyle makes the notification show with a larger media layout and wires it to the MediaSession for lock-screen control and speakers
        style = MediaStyle()
        style.setMediaSession(self.session.getSessionToken())
        style.setShowActionsInCompactView(1 if self.on_previous else 0)
        self._media_style = style
        self.builder.setStyle(style)

        # Update the playback state (position, playing/paused, available actions)
        self.syncMediaSession()

        manager = get_notification_manager()
        manager.notify(self.notification_id, self.builder.build())
        self.already_built=1
        # A build happened: consume any queued build request (see setMediaController).
        self._build_pending = False

    def _set_skip_callback(self, which_, callback):
        """Assign or clear a skip callback and keep the UI/session in sync.

        A callback enables the matching notification action; an explicit None
        removes it.
        """

        if which_ == "next":
            self.on_next = callback
        else:
            self.on_previous = callback

        # Until __setup_media_session runs, self.listener is still the listener
        # *class*; writing to it would mutate the class for every notification.
        # Setup copies self.on_next / self.on_previous into the instance itself.
        if self.listener is not None:
            if which_ == "next":
                self.listener.next_music = callback
            else:
                self.listener.prev_music = callback

        if not self.already_built or not self.mediaController:
            return

        self._format_buttons()
        self.syncMediaSession()
        if self._media_style is not None:
            self._media_style.setShowActionsInCompactView(1 if self.on_previous else 0)
            self.builder.setStyle(self._media_style)
        self.refresh()

    def setNext(self, callback):
        """Set the Next-track callback, or clear it with an explicit None."""
        self._set_skip_callback("next", callback)

    def setPrev(self, callback):
        """Set the Previous-track callback, or clear it with an explicit None."""
        self._set_skip_callback("prev", callback)

    def _showPauseIcon(self):
        logger.debug("showing pause icon")
        self._format_buttons()
        # On Android 13+, MediaSession playback state needs sync to display buttons properly
        self.syncMediaSession()
        self.refresh()

    def _showPlayIcon(self):
        logger.debug("showing play icon")
        self._format_buttons()
        # On Android 13+, MediaSession playback state needs sync to display buttons properly
        self.syncMediaSession()
        self.refresh()

    def setTitle(self,title:str):
        self._title = title
        if self.already_built:
            # Push the change into the live notification (plain controllers
            # never re-dispatch on_load to trigger a rebuild). Quiet before the
            # first build: _build_notification picks the field up as before.
            self.refresh()

    def setArtist(self,artist:str):
        self._artist = artist
        if self.already_built:
            self.refresh()

    def setNowPlaying(self, title: str, artist: str):
        """Atomically set and push the current track's title/artist.

        Preferred over separate setTitle/setArtist on a track change: one
        refresh (and one artwork decode) instead of two.
        """
        self._title = title
        self._artist = artist
        if self.already_built:
            self.refresh()

    def setLargeIcon(self,music_path=None,img_path=None):
        if img_path:
            image_absolute_path = get_img_absolute_path(img_path)
            bitmap = get_bitmap_from_path(image_absolute_path)
            if not bitmap:
                logger.error("Failed getting bitmap from path")
                bitmap = get_default_large_icon()
            if bitmap is not None:
                self.builder.setLargeIcon(bitmap)
        elif music_path:
            if music_path == getattr(self, "_last_icon_source", None):
                # Same track as the last decode - refresh() re-applies now-playing
                # info on every play/pause/transport update; don't re-decode.
                return
            self._last_icon_source = music_path
            bitmap = None
            try:
                retriever = MediaMetadataRetriever()
                if str(music_path).startswith("content://"):
                    retriever.setDataSource(self.context, Uri.parse(music_path))
                else:
                    retriever.setDataSource(music_path)
                art_bytes = retriever.getEmbeddedPicture()
                if art_bytes:
                    bitmap = BitmapFactory.decodeByteArray(art_bytes, 0, len(art_bytes))
            except Exception as error_getting_art_bytes:
                logger.exception(error_getting_art_bytes)
                traceback.print_exc()
            if bitmap is None:
                # No embedded picture: use default app icon
                bitmap = get_default_large_icon()
            if bitmap is not None:
                self.builder.setLargeIcon(bitmap)

    def syncMediaSession(self, *args):
        """
        This syncs notification Slider position and buttons with current Media state
        This method doesn't require polling, that's auto handled by Android
        Only call once when Media position or state changes by user action.
        """
        # This method is only achieved by updating the MediaSession playback state.
        # NOTE: MediaSession playback state updates progress bar without clock schedules
        if self.session is None:
            return None

        if not self.mediaController:
            return None

        is_playing = isMediaPlaying(self.mediaController)
        current_ms = int(self.mediaController.get_pos() * 1000)
        logger.debug(f"updating progress bar to milliseconds:{current_ms}")

        actions = (
                PlaybackState.ACTION_PLAY
                | PlaybackState.ACTION_PAUSE
                | PlaybackState.ACTION_SEEK_TO
                | PlaybackState.ACTION_PLAY_PAUSE
                | PlaybackState.ACTION_FAST_FORWARD
                | PlaybackState.ACTION_REWIND
        )
        if self.on_next:
            actions |= PlaybackState.ACTION_SKIP_TO_NEXT
        if self.on_previous:
            actions |= PlaybackState.ACTION_SKIP_TO_PREVIOUS
        state_builder = PlaybackStateBuilder()
        state = PlaybackState.STATE_PLAYING if is_playing else PlaybackState.STATE_PAUSED
        state_builder.setState(state, current_ms, 1.0)
        state_builder.setActions(actions)
        self.session.setPlaybackState(state_builder.build())
        return None

    def syncPlaybackState(self):
        """Refresh the notification for a controller whose playback changed.

        Controllers that dispatch ``state``/``on_seek`` (e.g. ``SoundLoader``)
        update the notification automatically. Call this after your own code
        starts, pauses or seeks a media controller that does not dispatch those
        events - including once when your custom player becomes ready, so the
        notification can be built.
        """
        if self.mediaController is None:
            return None
        if not self.already_built:
            if _sound_is_loaded(self._bound_instance):
                self._build_if_media_session_setup_is_done()
            return None
        self._parse_state(None, self.mediaController.state)
        return None

    def refresh(self):
        """Refresh the notification, keeping now-playing info in sync.

        Re-applies title/artist/artwork and the MediaSession metadata before
        re-posting, so a refresh (play/pause, transport, setNext/setPrev, or a
        track change via setTitle/setArtist/setNowPlaying) can never surface
        stale track info.
        """
        if self.already_built:
            if self.session is not None and self.mediaController is not None:
                self._apply_now_playing()
            get_notification_manager().notify(self.notification_id,self.builder.build())
        else:
            logger.warning("Can't refresh notification because it doesn't have Base parameters created in MediaNotification._build_notification")

    def release(self):
        """Clean up resources when the app shuts down.

        Final teardown: call it once from ``App.on_stop()``. ``MediaNotification``
        is a singleton that keeps a single ``MediaSession`` for the whole app and
        intentionally does not recreate it on later constructions, so releasing
        between tracks would leave the next track with a dead session (controls
        and lock-screen stop working). Only the sound player is swapped per track.
        """
        self._released = True
        self._build_pending = False
        handler = self._setup_handler
        runnable = self._setup_runnable
        if handler is not None and runnable is not None:
            try:
                handler.removeCallbacks(runnable)
            except Exception as error_removing_callback:
                logger.error(f"Failed to cancel pending media-session setup: {error_removing_callback}")
        self._setup_handler = None
        self._setup_runnable = None
        if self.listener is not None and MediaButtonReceiver is not None:
            MediaButtonReceiver.setListener(None)
        if self._service_receiver is not None and self.context is not None:
            try:
                self.context.unregisterReceiver(self._service_receiver)
            except Exception as error_unregistering_receiver:
                logger.error(f"Failed to unregister service media-button receiver: {error_unregistering_receiver}")
            self._service_receiver = None
        if self.session:
            try:
                self.session.setActive(False)
                self.session.release()
            except Exception as error_releasing_session:
                logger.error(f"Failed to release media session: {error_releasing_session}")
        self.session = None
        self.listener = None
        self.callback = None
        self.already_built = False

    def start_foreground_service(self, service_types: list[str] | None = None):
        """Start a foreground service and show this notification.

        Call this from within a running Android service.

        If None, `["mediaPlayback"]` is used.

        Args:
            service_types: Android foreground service types, for example
                ["mediaPlayback"] or ["location", "microphone"].


        Example:
            >>> notification = MediaNotification(...)
            >>> notification.start_foreground_service(service_types=["mediaPlayback"])
        """
        if not on_android_platform():
            logger.warning("Foreground services are only supported on Android.")
            return
        promote_service_to_foreground(notification_id=self.notification_id, builder=self.builder, service_types= service_types or ["mediaPlayback"])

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
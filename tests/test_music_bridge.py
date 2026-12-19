"""Unit tests for the fixed-package music bridge references (desktop-only).

These pin the strings pyjnius uses on Android to locate the bridge class
``org.android_notify.music.MediaSessionCallback`` and its nested listener
interface. If they drift from the pre-compiled Maven bridge artifact
(``io.github.fector101:android-notify-music-bridge``), the media buttons on the
notification silently stop working.
"""

import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


class TestMusicBridgeIdentifiers(unittest.TestCase):

    def test_fixed_bridge_identifiers(self):
        import android_notify.media as music
        import android_notify.media.helper as media_helper

        self.assertEqual(music.MUSIC_BRIDGE_PACKAGE, "org.android_notify.music")
        self.assertEqual(music.JAVA_FILE_NAME, "MediaSessionCallback")
        self.assertEqual(
            music.bridge_interface_class,
            "org/android_notify/music/MediaSessionCallback$MediaSessionListener",
        )
        self.assertEqual(
            media_helper.MEDIA_BUTTON_RECEIVER_NAME,
            "MediaSessionCallback$MediaButtonReceiver",
        )

    def test_desktop_facade_still_loads(self):
        from android_notify.internal.facade import MediaSessionCallback

        callback = MediaSessionCallback(listener=None)
        self.assertIsNotNone(callback)

    def test_legacy_file_content_uses_fixed_package(self):
        from android_notify.media.music.helper import JAVA_CALLBACK_FILE_CONTENT

        self.assertIn("package org.android_notify.music;", JAVA_CALLBACK_FILE_CONTENT)
        self.assertNotIn("com.example.android_notify", JAVA_CALLBACK_FILE_CONTENT)
        self.assertIn("MediaSessionCallback", JAVA_CALLBACK_FILE_CONTENT)

    def test_action_buttons_use_bridge_solid_icons(self):
        import android_notify.media as music

        music.MediaNotification._instance = None
        notification = music.MediaNotification(SimpleNamespace(state="play"), on_next=True, on_previous=True)
        notification.builder = SimpleNamespace(mActions=[])
        notification.builder.addAction = notification.builder.mActions.append
        notification._MediaNotification__create_media_button_intent = lambda key_code: key_code

        class CapturingAction:
            def __init__(self, icon, _title, _intent):
                self.icon = icon

            def build(self):
                return self

        with mock.patch.object(music, "ActionBuilder", CapturingAction):
            notification._format_buttons()
            self.assertEqual(
                [action.icon for action in notification.builder.mActions],
                [
                    music.MediaActionDrawable.an_media_previous,
                    music.MediaActionDrawable.an_media_pause,
                    music.MediaActionDrawable.an_media_next,
                ],
            )

            notification.mediaController.instance.state = "pause"
            notification._format_buttons()
            self.assertEqual(
                [action.icon for action in notification.builder.mActions],
                [
                    music.MediaActionDrawable.an_media_previous,
                    music.MediaActionDrawable.an_media_play,
                    music.MediaActionDrawable.an_media_next,
                ],
            )

    def test_action_buttons_fall_back_without_bridge_icons(self):
        import android_notify.media as music

        music.MediaNotification._instance = None
        notification = music.MediaNotification(SimpleNamespace(state="play"))
        notification.builder = SimpleNamespace(mActions=[])
        notification.builder.addAction = notification.builder.mActions.append
        notification._MediaNotification__create_media_button_intent = lambda key_code: key_code

        class CapturingAction:
            def __init__(self, icon, _title, _intent):
                self.icon = icon

            def build(self):
                return self

        with (
            mock.patch.object(music, "MediaActionDrawable", None),
            mock.patch.object(music, "ActionBuilder", CapturingAction),
        ):
            notification._format_buttons()
        self.assertEqual(
            [action.icon for action in notification.builder.mActions],
            [music.R_drawable.ic_media_pause],
        )


class TestMediaBridgeLookup(unittest.TestCase):
    class JavaException(Exception):
        def __init__(self, classname):
            super().__init__(classname)
            self.classname = classname

    def setUp(self):
        from android_notify.media import helper

        self.helper = helper
        self.bridge = object()
        self.autoclass = mock.Mock(return_value=self.bridge)
        self.missing = self.JavaException("java.lang.ClassNotFoundException")
        fake_jnius = SimpleNamespace(jnius=SimpleNamespace(JavaException=self.JavaException))
        for name, value in (
            ("jnius", fake_jnius),
            ("autoclass", self.autoclass),
            ("get_package_name", lambda: "com.example.player"),
        ):
            patcher = mock.patch.object(helper, name, value, create=True)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_prefers_maven_bridge_and_uses_its_listener_interface(self):
        result = self.helper.get_media_session_callback_class()

        self.assertIs(result["MediaSessionCallback"], self.bridge)
        self.assertEqual(result["bridge_interface_class"],
                         "org/android_notify/music/MediaSessionCallback$MediaSessionListener")
        self.autoclass.assert_called_once_with("org.android_notify.music.MediaSessionCallback")

    def test_missing_maven_bridge_falls_back_to_app_package(self):
        self.autoclass.side_effect = [self.missing, self.bridge]

        result = self.helper.get_media_session_callback_class()

        self.assertIs(result["MediaSessionCallback"], self.bridge)
        self.assertEqual(result["bridge_interface_class"],
                         "com/example/player/MediaSessionCallback$MediaSessionListener")
        self.assertEqual(self.autoclass.call_args_list, [
            mock.call("org.android_notify.music.MediaSessionCallback"),
            mock.call("com.example.player.MediaSessionCallback"),
        ])

    def test_failed_callback_lookup_clears_both_values(self):
        for error, expected_attempts in (
            (self.missing, 2),
            (self.JavaException("java.lang.LinkageError"), 1),
        ):
            with self.subTest(error=error):
                self.autoclass.reset_mock()
                self.autoclass.side_effect = error

                result = self.helper.get_media_session_callback_class()

                self.assertIsNone(result["MediaSessionCallback"])
                self.assertIsNone(result["bridge_interface_class"])
                self.assertEqual(self.autoclass.call_count, expected_attempts)

    def test_optional_bridge_classes_can_be_missing(self):
        for lookup, class_name in (
            (self.helper.get_media_button_receiver_class,
             "org.android_notify.music.MediaSessionCallback$MediaButtonReceiver"),
            (self.helper.get_media_action_drawable, "org.android_notify.music.R$drawable"),
        ):
            with self.subTest(class_name=class_name):
                self.autoclass.side_effect = [self.bridge, self.missing]
                self.autoclass.reset_mock()

                self.assertIs(lookup(), self.bridge)
                self.assertIsNone(lookup())
                self.assertEqual(self.autoclass.call_args_list, [mock.call(class_name)] * 2)


class TestMediaButtonReceiverRouting(unittest.TestCase):

    def setUp(self):
        import android_notify.media as music

        self.music = music
        music.MediaNotification._instance = None
        music._active_music_notification = None

    def tearDown(self):
        self.music.MediaNotification._instance = None
        self.music._active_music_notification = None

    def test_action_pending_intent_targets_bridge_receiver(self):
        music = self.music
        receiver = object()
        context = object()

        class Controller:
            source = "/tmp/test.ogg"
            length = 1.0
            state = "play"

            def play(self):
                pass

            def pause(self):
                pass

            def seek(self, _position):
                pass

            def get_pos(self):
                return 0.0

        class Intent:
            ACTION_MEDIA_BUTTON = "android.intent.action.MEDIA_BUTTON"
            EXTRA_KEY_EVENT = "android.intent.extra.KEY_EVENT"

            def __init__(self, actual_context, actual_receiver):
                self.component = (actual_context, actual_receiver)
                self.extras = {}
                self.action = None

            def setAction(self, action):
                self.action = action

            def putExtra(self, key, value):
                self.extras[key] = value

        class KeyEvent:
            ACTION_DOWN = 0
            KEYCODE_MEDIA_NEXT = 87

            def __init__(self, action, key_code):
                self.action = action
                self.key_code = key_code

        class PendingIntent:
            FLAG_UPDATE_CURRENT = 1
            FLAG_IMMUTABLE = 2
            call = None

            @classmethod
            def getBroadcast(cls, *args):
                cls.call = args
                return args

        notification = music.MediaNotification(Controller())
        notification.context = context
        with (
            mock.patch.object(music, "MediaButtonReceiver", receiver),
            mock.patch.object(music, "Intent", Intent),
            mock.patch.object(music, "KeyEvent", KeyEvent),
            mock.patch.object(music, "PendingIntent", PendingIntent),
            mock.patch.object(music, "BuildVersion", type("BuildVersion", (), {"SDK_INT": 31})),
            mock.patch.object(music, "cast", lambda _type, value: value),
        ):
            result = notification._MediaNotification__create_media_button_intent(
                KeyEvent.KEYCODE_MEDIA_NEXT
            )

        self.assertEqual(result, PendingIntent.call)
        actual_context, request_code, intent, flags = PendingIntent.call
        self.assertIs(actual_context, context)
        self.assertEqual(request_code, KeyEvent.KEYCODE_MEDIA_NEXT)
        self.assertEqual(intent.component, (context, receiver))
        self.assertEqual(intent.action, Intent.ACTION_MEDIA_BUTTON)
        self.assertEqual(
            intent.extras[Intent.EXTRA_KEY_EVENT].key_code,
            KeyEvent.KEYCODE_MEDIA_NEXT,
        )
        self.assertEqual(flags, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)

    def test_receiver_is_declared_in_aar_manifest(self):
        root = Path(__file__).resolve().parents[1]
        manifest = (
            root
            / "bridges"
            / "android"
            / "android-notify-music-bridge"
            / "src"
            / "main"
            / "AndroidManifest.xml"
        ).read_text(encoding="utf-8")

        self.assertIn(
            "org.android_notify.music.MediaSessionCallback$MediaButtonReceiver",
            manifest,
        )
        self.assertIn('android:exported="false"', manifest)

    def test_bridge_declares_solid_vector_action_icons(self):
        root = Path(__file__).resolve().parents[1]
        resources = root / "bridges" / "android" / "android-notify-music-bridge" / "src" / "main" / "res" / "drawable"

        for icon in ("play", "pause", "previous", "next"):
            with self.subTest(icon=icon):
                content = (resources / f"an_media_{icon}.xml").read_text(encoding="utf-8")
                self.assertIn('android:fillColor="#FFFFFFFF"', content)
                self.assertIn("android:pathData=", content)
                self.assertNotIn("android:stroke", content)


class TestServiceModeMediaSession(unittest.TestCase):

    def setUp(self):
        import android_notify.media as music

        self.music = music
        music.MediaNotification._instance = None
        music._active_music_notification = None

    def tearDown(self):
        self.music.MediaNotification._instance = None
        self.music._active_music_notification = None

    def _make_notification(self):
        music = self.music

        class Controller:
            source = "/tmp/test.ogg"
            length = 1.0
            state = "play"

            def play(self):
                pass

            def pause(self):
                pass

            def seek(self, _position):
                pass

            def get_pos(self):
                return 0.0

        n = music.MediaNotification(Controller())
        n.context = mock.Mock()
        n.context.getPackageName.return_value = "com.example.app"
        n.builder = mock.Mock()
        return n

    def test_service_receiver_registered_not_exported_on_api_33(self):
        music = self.music
        n = self._make_notification()
        receiver_instance = object()

        class FakeIntentFilter:
            def __init__(self, action):
                self.action = action

        with (
            mock.patch.object(music, "from_service_file", return_value=True),
            mock.patch.object(music, "BuildVersion", type("BuildVersion", (), {"SDK_INT": 33})),
            mock.patch.object(music, "IntentFilter", FakeIntentFilter),
            mock.patch.object(music, "Intent", type("Intent", (), {"ACTION_MEDIA_BUTTON": "android.intent.action.MEDIA_BUTTON"})),
            mock.patch.object(music, "MediaButtonReceiver", lambda: receiver_instance),
        ):
            n._MediaNotification__register_service_receiver()

        n.context.registerReceiver.assert_called_once_with(
            receiver_instance,
            mock.ANY,
            4,
        )
        self.assertIs(n._service_receiver, receiver_instance)

    def test_service_receiver_registered_on_api_below_33(self):
        # < 33 lacks RECEIVER_NOT_EXPORTED; registration is still needed for
        # service-process delivery, so we register without the export flag and
        # rely on package-scoped intents.
        music = self.music
        n = self._make_notification()
        receiver_instance = object()

        class FakeIntentFilter:
            def __init__(self, action):
                self.action = action

        with (
            mock.patch.object(music, "from_service_file", return_value=True),
            mock.patch.object(music, "BuildVersion", type("BuildVersion", (), {"SDK_INT": 31})),
            mock.patch.object(music, "IntentFilter", FakeIntentFilter),
            mock.patch.object(music, "Intent", type("Intent", (), {"ACTION_MEDIA_BUTTON": "android.intent.action.MEDIA_BUTTON"})),
            mock.patch.object(music, "MediaButtonReceiver", lambda: receiver_instance),
        ):
            n._MediaNotification__register_service_receiver()

        n.context.registerReceiver.assert_called_once_with(receiver_instance, mock.ANY)
        self.assertIs(n._service_receiver, receiver_instance)

    def test_service_action_intent_targets_package_when_dynamic_receiver_registered(self):
        music = self.music
        n = self._make_notification()
        n._service_receiver = object()  # dynamic receiver is active (service process)
        receiver_cls = object()

        class Intent:
            ACTION_MEDIA_BUTTON = "android.intent.action.MEDIA_BUTTON"
            EXTRA_KEY_EVENT = "android.intent.extra.KEY_EVENT"

            def __init__(self, *args):
                self.args = args
                self.action = None
                self.extras = {}
                self.package = None

            def setPackage(self, pkg):
                self.package = pkg

            def setAction(self, action):
                self.action = action

            def putExtra(self, key, value):
                self.extras[key] = value

        class KeyEvent:
            ACTION_DOWN = 0
            KEYCODE_MEDIA_PLAY = 126

            def __init__(self, action, key_code):
                self.action = action
                self.key_code = key_code

        class PendingIntent:
            FLAG_UPDATE_CURRENT = 1
            FLAG_IMMUTABLE = 2

            @classmethod
            def getBroadcast(cls, *args):
                return args

        with (
            mock.patch.object(music, "from_service_file", return_value=True),
            mock.patch.object(music, "MediaButtonReceiver", receiver_cls),
            mock.patch.object(music, "Intent", Intent),
            mock.patch.object(music, "KeyEvent", KeyEvent),
            mock.patch.object(music, "PendingIntent", PendingIntent),
            mock.patch.object(music, "BuildVersion", type("BuildVersion", (), {"SDK_INT": 31})),
            mock.patch.object(music, "cast", lambda _type, value: value),
        ):
            _, _, intent, _ = n._MediaNotification__create_media_button_intent(KeyEvent.KEYCODE_MEDIA_PLAY)

        # Dynamic service receiver handles the broadcast in-process; keep it package-scoped.
        self.assertEqual(intent.args, (Intent.ACTION_MEDIA_BUTTON,))
        self.assertEqual(intent.package, "com.example.app")

    def test_release_cancels_pending_setup_and_unregisters_receiver(self):
        music = self.music
        n = self._make_notification()
        n._released = False
        handler = mock.Mock()
        runnable = object()
        receiver = object()
        n._setup_handler = handler
        n._setup_runnable = runnable
        n._service_receiver = receiver
        n.session = mock.Mock()
        n.listener = object()
        n.already_built = True
        n._build_pending = True

        receiver_cls = mock.Mock()
        with mock.patch.object(music, "MediaButtonReceiver", receiver_cls):
            n.release()

        handler.removeCallbacks.assert_called_once_with(runnable)
        n.context.unregisterReceiver.assert_called_once_with(receiver)
        self.assertTrue(n._released)
        self.assertFalse(n._build_pending)
        self.assertIsNone(n._service_receiver)
        self.assertIsNone(n.session)
        self.assertIsNone(n._setup_handler)
        self.assertIsNone(n._setup_runnable)
        self.assertFalse(n.already_built)

    def test_setup_skips_when_released(self):
        music = self.music
        n = self._make_notification()
        n._released = True
        n._build_pending = True

        with (
            mock.patch.object(music, "MediaSession") as session_cls,
            mock.patch.object(music, "create_channel") as create_channel,
        ):
            n._MediaNotification__setup_media_session()

        session_cls.assert_not_called()
        create_channel.assert_not_called()
        self.assertIsNone(n.session)

    def test_register_receiver_failure_does_not_store_receiver(self):
        music = self.music
        n = self._make_notification()
        n.context.registerReceiver.side_effect = RuntimeError("boom")

        class FakeIntentFilter:
            def __init__(self, action):
                self.action = action

        with (
            mock.patch.object(music, "from_service_file", return_value=True),
            mock.patch.object(music, "BuildVersion", type("BuildVersion", (), {"SDK_INT": 33})),
            mock.patch.object(music, "IntentFilter", FakeIntentFilter),
            mock.patch.object(music, "Intent", type("Intent", (), {"ACTION_MEDIA_BUTTON": "android.intent.action.MEDIA_BUTTON"})),
            mock.patch.object(music, "MediaButtonReceiver", lambda: object()),
        ):
            n._MediaNotification__register_service_receiver()

        self.assertIsNone(n._service_receiver)


if __name__ == "__main__":
    unittest.main()
"""Desktop unit tests for notification IDs, dispatch, and text updates."""

import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from android_notify import core, sword
from android_notify.internal import android
from android_notify.widgets import texts


class TestNotificationIds(unittest.TestCase):
    def setUp(self):
        self.manager = mock.Mock()
        self.manager.getActiveNotifications.return_value = []
        self.patch(android, "_reserved_ids", set())
        self.patch(android, "_next_id", 1)
        self.patch(android, "on_android_platform", lambda: True)
        self.patch(android, "get_notification_manager", lambda: self.manager)
        self.patch(android, "BuildVersion", mock.Mock(SDK_INT=23))

    def patch(self, target, name, value):
        patcher = mock.patch.object(target, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_allocator_skips_active_and_reserved_ids(self):
        self.manager.getActiveNotifications.return_value = [
            mock.Mock(**{"getId.return_value": 1}),
            mock.Mock(**{"getId.return_value": 3}),
        ]

        self.assertEqual(android.get_unique_id(), 2)
        self.assertEqual(android.get_unique_id(), 4)

    def test_allocator_wraps_to_first_free_positive_id(self):
        android.reserve_notification_id(1)
        highest_id = android.JAVA_INT_RANGE - 1
        android.reserve_notification_id(highest_id)

        self.assertEqual(android.get_unique_id(highest_id), 2)

    def test_unusable_candidates_start_at_one(self):
        for candidate, expected in ((0, 1), (-7, 2), ("19", 3)):
            with self.subTest(candidate=candidate):
                self.assertEqual(android.get_unique_id(candidate), expected)

    def test_parallel_allocations_are_distinct_without_tray_lookup(self):
        android.BuildVersion.SDK_INT = 22

        with ThreadPoolExecutor(max_workers=4) as pool:
            allocated = list(pool.map(android.get_unique_id, [1] * 24))

        self.assertEqual(len(set(allocated)), len(allocated))
        self.manager.getActiveNotifications.assert_not_called()

    def test_simple_send_and_notification_instances_share_reservations(self):
        android.BuildVersion.SDK_INT = 22
        # Use desktop construction for the object API; both APIs run the real
        # allocator while the simulated tray cannot report any IDs.
        self.patch(sword, "on_android_platform", lambda: False)
        self.patch(sword.Notification, "notification_ids", [])
        context = mock.Mock()
        context.getSystemService.return_value = self.manager
        builders = [mock.Mock(), mock.Mock()]
        self.patch(core, "on_android_platform", lambda: True)
        self.patch(core, "get_python_activity_context", lambda: context)
        self.patch(core, "asks_permission_if_needed", mock.Mock())
        self.patch(core, "BuildVersion", android.BuildVersion)
        self.patch(core, "NotificationCompatBuilder", mock.Mock(side_effect=builders))

        explicit = sword.Notification(id=1)
        automatic = sword.Notification()
        first = core.send_notification("Title only")
        second = core.send_notification("Title", "Body")

        self.assertEqual(explicit.id, 1)
        self.assertEqual(sword.Notification(id=explicit.id).id, explicit.id)
        self.assertEqual(len({explicit.id, automatic.id, first, second}), 4)
        builders[0].setContentText.assert_called_once_with("")
        builders[1].setContentText.assert_called_once_with("Body")
        self.assertEqual(self.manager.notify.call_args_list, [
            mock.call(first, builders[0].build.return_value),
            mock.call(second, builders[1].build.return_value),
        ])


class TestNotificationDispatch(unittest.TestCase):
    def test_service_dispatch_checks_permission(self):
        for granted in (False, True):
            with self.subTest(granted=granted):
                builder, manager = mock.Mock(), mock.Mock()
                with (
                    mock.patch.object(android, "from_service_file", return_value=True),
                    mock.patch.object(android, "on_flet_app", return_value=False),
                    mock.patch.object(android, "has_notification_permission",
                                      return_value=granted) as permission,
                    mock.patch.object(android, "get_notification_manager", return_value=manager),
                ):
                    android.dispatch_notification(9, builder)

                permission.assert_called_once_with()
                if granted:
                    manager.notify.assert_called_once_with(9, builder.build.return_value)
                else:
                    builder.build.assert_not_called()
                    manager.notify.assert_not_called()


class TestTextUpdates(unittest.TestCase):
    def test_none_does_not_replace_existing_text_or_style(self):
        cases = (
            (texts.set_title, (None,)),
            (texts.set_message, (None,)),
            (texts.set_sub_text, (None,)),
            (texts.set_big_text, (None, "Title", "Summary")),
            (texts.set_big_text, ("Body", None, "Summary")),
            (texts.set_big_text, ("Body", "Title", None)),
        )
        with (
            mock.patch.object(texts, "on_android_platform", return_value=True),
            mock.patch.object(texts, "String") as java_string,
            mock.patch.object(texts, "NotificationCompatBigTextStyle") as style,
        ):
            for setter, args in cases:
                with self.subTest(setter=setter.__name__, args=args):
                    builder = mock.Mock()
                    self.assertIsNone(setter(builder, *args))
                    self.assertEqual(builder.mock_calls, [])
            java_string.assert_not_called()
            style.assert_not_called()

    def test_empty_string_can_still_clear_text(self):
        cases = (
            (texts.set_title, "setContentTitle"),
            (texts.set_message, "setContentText"),
            (texts.set_sub_text, "setSubText"),
        )
        with (
            mock.patch.object(texts, "on_android_platform", return_value=True),
            mock.patch.object(texts, "String", str),
        ):
            for setter, method in cases:
                with self.subTest(setter=setter.__name__):
                    builder = mock.Mock()
                    setter(builder, "")
                    getattr(builder, method).assert_called_once_with("")


if __name__ == "__main__":
    unittest.main()

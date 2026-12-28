# Quick Start

> Most runnable examples have an **In-App** / **Pydroid 3** toggle. The **Pydroid 3** tab wraps the same snippet in a Kivy app with a *Run Code* button, so you can copy it into [Pydroid 3](https://play.google.com/store/apps/details?id=ru.iiec.pydroid3) and run it straight on your phone.

## Basic notification

::: code-group

```python [In-App]
from android_notify import Notification

Notification(
    title="Hello",
    message="This is a basic notification."
).send()
```

```python [Pydroid 3]
from kivy.app import App
from kivy.uix.button import Button

class MainApp(App):
    def build(self):
        return Button(
            text="Run Code",
            on_press=self.run_code,
            size_hint=[None, None],
            size=[200, 100],
            pos_hint={"center_y": .5, "center_x": .5}
        )

    def run_code(self, *args):
        from android_notify import Notification
        
        Notification(
            title="Hello",
            message="This is a basic notification."
        ).send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![basic notification](/assets/basicnoti.jpg)

## How it works

- `Notification` builds and dispatches a notification on the device (Android 4.1 and above).
- `NotificationHandler` handles permission requests, app activation on notification click, and reading the data attached to a clicked notification.
- `send_notification(...)` is the functional equivalent of `Notification(...).send()`.
- `NotificationStyles` is a deprecated (v1.59) convenience class. Prefer the dedicated methods (`setBigPicture`, `setLargeIcon`, `setBigText`, `setLines`, ...) on the `Notification` instance.

## Permissions

On Android 13+, the library automatically asks for the `POST_NOTIFICATIONS` permission when you create a notification. You can also request it manually:

::: code-group

```python [In-App]
from android_notify import NotificationHandler

NotificationHandler.asks_permission()
```

```python [Pydroid 3]
from kivy.app import App
from kivy.uix.button import Button

class MainApp(App):
    def build(self):
        return Button(
            text="Run Code",
            on_press=self.run_code,
            size_hint=[None, None],
            size=[200, 100],
            pos_hint={"center_y": .5, "center_x": .5}
        )

    def run_code(self, *args):
        from android_notify import NotificationHandler
        
        NotificationHandler.asks_permission()

if __name__ == '__main__':
    MainApp().run()

```

:::
Check whether permission is already granted:

::: code-group

```python [In-App]
from android_notify import NotificationHandler

has_permission = NotificationHandler.has_permission()
```

```python [Pydroid 3]
from kivy.app import App
from kivy.uix.button import Button

class MainApp(App):
    def build(self):
        return Button(
            text="Run Code",
            on_press=self.run_code,
            size_hint=[None, None],
            size=[200, 100],
            pos_hint={"center_y": .5, "center_x": .5}
        )

    def run_code(self, *args):
        from android_notify import NotificationHandler
        
        has_permission = NotificationHandler.has_permission()

if __name__ == '__main__':
    MainApp().run()

```

:::
# Notifications & Styles

## Images

Source can be local file paths or complete URLs, except `setSmallIcon` which only accepts local `png` files.

| Method | Description |
| --- | --- |
| `setBigPicture` | Shows an image below the notification when the user expands it. |
| `setLargeIcon` | Appears at the right side of the notification content. |
| `setSmallIcon` | Changes the app icon to a custom `png`. |
| `setColor` | Changes the app icon background color. |

### Big Picture

Shows a large image when the notification is expanded:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title='Picture Alert!',
    message='This notification uses the setBigPicture method.'
)
notification.setBigPicture("https://i.pravatar.cc/300")
notification.send()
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
        
        notification = Notification(
            title='Picture Alert!',
            message='This notification uses the setBigPicture method.'
        )
        notification.setBigPicture("https://i.pravatar.cc/300")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![big picture](/assets/bigpicturenoti.jpg)

### Large Icon

Appears at the right side of the notification content:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="FabianDev_",
    message="A twitter about some programming stuff."
)
notification.setLargeIcon("https://i.pravatar.cc/300")
notification.send()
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
        
        notification = Notification(
            title="FabianDev_",
            message="A twitter about some programming stuff."
        )
        notification.setLargeIcon("https://i.pravatar.cc/300")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![large icon](/assets/largeicon.jpg)

### Both images

Use `setBigPicture` and `setLargeIcon` together on the same notification:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title='Picture Alert!',
    message='This notification uses setLargeIcon and setBigPicture together.'
)
notification.setBigPicture("https://i.pravatar.cc/300")
notification.setLargeIcon("https://i.pravatar.cc/300")
notification.send()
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
        
        notification = Notification(
            title='Picture Alert!',
            message='This notification uses setLargeIcon and setBigPicture together.'
        )
        notification.setBigPicture("https://i.pravatar.cc/300")
        notification.setLargeIcon("https://i.pravatar.cc/300")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![both images](/assets/images-methods.jpg)

### Custom Small Icon

Changes the app icon. Must be a local `png` file (otherwise it renders as a black box):

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title='Custom Icon',
    message='This notification uses setSmallIcon.'
)
notification.setSmallIcon("icons/butterfly.png")
notification.send()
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
        
        notification = Notification(
            title='Custom Icon',
            message='This notification uses setSmallIcon.'
        )
        notification.setSmallIcon("icons/butterfly.png")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![custom icon](/assets/custom_icon.jpg)

### Custom Color

Changes the app icon background color. Strings like `red`, `green`, `blue` work without a hex code:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title='Custom Icon and Color',
    message='This notification uses setColor and setSmallIcon.'
)
notification.setColor("red")  # or "#FF0000"
notification.setSmallIcon("icons/butterfly.png")
notification.send()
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
        
        notification = Notification(
            title='Custom Icon and Color',
            message='This notification uses setColor and setSmallIcon.'
        )
        notification.setColor("red")  # or "#FF0000"
        notification.setSmallIcon("icons/butterfly.png")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![custom color icon](/assets/custom_color_icon.jpg)

### Online Images

Local paths or URLs both work. For online images the URL should start with `https://` and you need the internet permission (`android.permissions = INTERNET`) in your `buildozer.spec` or `pyproject.toml`:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="Using Online Image",
    message="Pass image URL as path to setBigPicture."
)
notification.setBigPicture("https://www.python.org/static/img/python-logo.png")
notification.send()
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
        
        notification = Notification(
            title="Using Online Image",
            message="Pass image URL as path to setBigPicture."
        )
        notification.setBigPicture("https://www.python.org/static/img/python-logo.png")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![online image](/assets/online-img.jpg)

## Progress bar

- `updateProgressBar(current_value, message, title)` - update progress in real-time.
- `showInfiniteProgressBar` - shows an infinite progress animation.
- `removeProgressBar(message, show_on_update=True, title)` - cleanly remove the progress bar. It optionally shows the final update briefly before hiding (`show_on_update=True`).

::: code-group

```python [In-App]
from android_notify import Notification
from kivy.clock import Clock

progress = 0

notification = Notification(
    title="Downloading...", message="0% downloaded",
    progress_current_value=0, progress_max_value=100
)
notification.send()

def update_progress(dt):
    global progress
    progress = min(progress + 10, 100)

    if progress == 100:
        notification.removeProgressBar(title="File Downloaded", message="super_large_file.zip")
    elif progress >= 80:
        notification.showInfiniteProgressBar()
    else:
        notification.updateProgressBar(progress, f"{progress}% downloaded")

    return progress < 100  # Ends loop when reaching 100%

Clock.schedule_interval(update_progress, 3)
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
                global progress
        from android_notify import Notification
        from kivy.clock import Clock
        
        progress = 0
        
        notification = Notification(
            title="Downloading...", message="0% downloaded",
            progress_current_value=0, progress_max_value=100
        )
        notification.send()
        
        def update_progress(dt):
            global progress
            progress = min(progress + 10, 100)
        
            if progress == 100:
                notification.removeProgressBar(title="File Downloaded", message="super_large_file.zip")
            elif progress >= 80:
                notification.showInfiniteProgressBar()
            else:
                notification.updateProgressBar(progress, f"{progress}% downloaded")
        
            return progress < 100  # Ends loop when reaching 100%
        
        Clock.schedule_interval(update_progress, 3)

if __name__ == '__main__':
    MainApp().run()

```

:::
![progressbar](/assets/progressbar.gif)

**Update frequency**: Android ignores updates faster than **0.5 seconds**. android-notify automatically handles rapid updates by cancelling old ones if a new update arrives within 1 second.

## Texts

| Method | Description |
| --- | --- |
| `addLine` | Adds a line to the notification, useful for inbox style. |
| `setSubText` | Sets a smaller text that appears at the side of the app name. |
| `setBigText` | Sets a longer text that appears when the notification is expanded. |
| `updateTitle` | Updates the title text of the notification. |
| `updateMessage` | Updates the main message text of the notification. |

### Sub Text

A smaller text that appears beside the app name, often used to provide context like download seconds remaining:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="Downloading...",
    message="70% downloaded",
    progress_max_value=100,
)
notification.setSubText("19 secs left")
notification.send()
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
        
        notification = Notification(
            title="Downloading...",
            message="70% downloaded",
            progress_max_value=100,
        )
        notification.setSubText("19 secs left")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![sub text](/assets/sub-text.jpg)

### Multi-Line (Inbox Style)

Use `addLine` to add each line. Lines are revealed when the user expands the notification:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="5 New mails from Frank",
    message="Check them out",
)
notification.setSubText("FabianCodes")
notification.setLargeIcon("https://i.pravatar.cc/300")
notification.addLine("Re: Planning")
notification.addLine("Delivery on its way")
notification.addLine("Follow-up")
notification.send()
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
        
        notification = Notification(
            title="5 New mails from Frank",
            message="Check them out",
        )
        notification.setSubText("FabianCodes")
        notification.setLargeIcon("https://i.pravatar.cc/300")
        notification.addLine("Re: Planning")
        notification.addLine("Delivery on its way")
        notification.addLine("Follow-up")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![inbox](/assets/inbox_text.gif)

### Big Text

A longer text that is revealed when the notification is expanded. The `message` acts as the sub-title:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="Article",
    message="History of Lorem Ipsum",
)
notification.setBigText("Lorem Ipsum is simply dummy text of the printing and ...")
notification.send()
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
        
        notification = Notification(
            title="Article",
            message="History of Lorem Ipsum",
        )
        notification.setBigText("Lorem Ipsum is simply dummy text of the printing and ...")
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![big text](/assets/big_text.gif)

## Buttons

You can add action buttons with custom callbacks. When a button is pressed the callback runs, and the app can open with the click.

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="Save Password?",
    message="The password was found in the leak database."
)

def save_password(*args):
    print("Saving password...")

def not_now(*args):
    print("Skipping...")

notification.addButton("Save", on_release=save_password)
notification.addButton("Not now", on_release=not_now)
notification.send()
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
        
        notification = Notification(
            title="Save Password?",
            message="The password was found in the leak database."
        )
        
        def save_password(*args):
            print("Saving password...")
        
        def not_now(*args):
            print("Skipping...")
        
        notification.addButton("Save", on_release=save_password)
        notification.addButton("Not now", on_release=not_now)
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
![buttons](/assets/btns.jpg)

### Broadcast buttons

By default a button callback runs when the app opens (or reopens). If you want a button to trigger a function **without opening the app**, pass a custom BroadcastReceiver name and an optional intent action:

::: code-group

```python [In-App]
from android_notify import Notification

notification = Notification(
    title="Save Password?",
    message="The password was found in the leak database."
)

def save_password(*args):
    print("Saving password...")

notification.addButton(
    "Save",
    on_release=save_password,
    receiver_name="PasswordReceiver",
    action="com.myapp.SAVE_PASSWORD"
)
notification.send()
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
        
        notification = Notification(
            title="Save Password?",
            message="The password was found in the leak database."
        )
        
        def save_password(*args):
            print("Saving password...")
        
        notification.addButton(
            "Save",
            on_release=save_password,
            receiver_name="PasswordReceiver",
            action="com.myapp.SAVE_PASSWORD"
        )
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
For a receiver declared in your manifest, visit the [android-notify wiki](https://github.com/Fector101/android_notify/wiki/How-to-Use-with-Broadcast-Listener) for the Java receiver setup.

#### Runtime broadcast receiver (v1.62+)

You can skip the Java receiver by registering an `android.broadcast.BroadcastReceiver` at runtime and marking the button `dynamic=True`. The action must be package-scoped; `get_package_name()` returns the package id used by your app.

::: code-group

```python [In-App]
from android.broadcast import BroadcastReceiver
from android_notify import Notification
from android_notify.config import get_package_name

package = get_package_name()


def on_broadcast(context, intent):
    print(f"Button action: {intent.getAction()}")


# Keep a reference. An unreferenced receiver can be collected and stop receiving.
receiver = BroadcastReceiver(
    on_broadcast,
    actions=[package + ".ACTION_STOP", package + ".ACTION_SKIP"],
)
receiver.start()

notification = Notification(title="Playback")
notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)
notification.addButton("Skip", action=package + ".ACTION_SKIP", dynamic=True)
notification.send()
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
        from android.broadcast import BroadcastReceiver
        from android_notify import Notification
        from android_notify.config import get_package_name
        
        package = get_package_name()
        
        
        def on_broadcast(context, intent):
            print(f"Button action: {intent.getAction()}")
        
        
        # Keep a reference. An unreferenced receiver can be collected and stop receiving.
        receiver = BroadcastReceiver(
            on_broadcast,
            actions=[package + ".ACTION_STOP", package + ".ACTION_SKIP"],
        )
        receiver.start()
        
        notification = Notification(title="Playback")
        notification.addButton("Stop", action=package + ".ACTION_STOP", dynamic=True)
        notification.addButton("Skip", action=package + ".ACTION_SKIP", dynamic=True)
        notification.send()

if __name__ == '__main__':
    MainApp().run()

```

:::
```{note}
`dynamic=True` sends an implicit, package-scoped broadcast that a runtime receiver can match. Do not also pass `receiver_name`; it is ignored with a warning when `dynamic=True`.
```

### Removing buttons

To remove all buttons from an already-sent notification, call `removeButtons()` and refresh it:

::: code-group

```python [In-App]
notification.removeButtons()
notification.refresh()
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
        notification.removeButtons()
        notification.refresh()

if __name__ == '__main__':
    MainApp().run()

```

:::
## Colored texts

You can customize the title and message colors. Using hex codes is safest.

```python
from android_notify import Notification

notification = Notification(
    title="Custom Colors",
    message="This notification uses custom title and message colors.",
    title_color="#FF5722",   # example hex
    message_color="#2196F3"
)
notification.send()
```

### Colored texts setup (dev)

To control the title and message colors you also need a custom notification layout in your app:

1. Create a folder named `res/layout` in your app.
2. Copy these files using the exact names:

`an_colored_basic_small.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical">

    <TextView
        android:id="@+id/title"
        android:layout_width="wrap_content"
        android:layout_height="0dp"
        android:layout_weight="1"
    />

</LinearLayout>
```

`an_colored_basic_large.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical">

    <TextView
        android:id="@+id/title"
        android:layout_width="wrap_content"
        android:layout_height="0dp"
        android:layout_weight="1"
    />

    <TextView
        android:id="@+id/message"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
    />

</LinearLayout>
```

3. In your `buildozer.spec` include these settings:

```ini
source.include_exts = py,kv,xml
android.add_resources = res
```

Then use the `title_color` and/or `message_color` params with hex color codes to control the colors.

## Notification styles overview

The library supports these styles (the deprecated `NotificationStyles` class exposed them; use the instance methods instead):

- `simple`
- `progress`
- `inbox`
- `big_text`
- `large_icon`
- `big_picture`
- `both_imgs`
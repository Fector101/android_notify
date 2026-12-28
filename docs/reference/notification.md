# Notification

Send a notification on Android.

**Parameters**

- `title` — Title of the notification.
- `message` — Message body.

**Style options**

- `progress_current_value` — Integer to set the progress bar current value.
- `progress_max_value` — Integer to set the max range for the progress bar.

**Advanced options**

- `id` — Pass in an old `id` to reuse an existing instance.
- `callback` — Function for the notification click.
- `channel_name` — `str`. Defaults to "Default Channel".
- `channel_id` — `str`. Defaults to "default_channel".
- `silent` — Boolean to make the notification silent.
- `app_icon` — Change the default app icon.

**Custom style options**

- `title_color` — Title color `str` (to be safe use a hex code).
- `message_color` — Message color `str` (to be safe use a hex code).

## Constructor

```python
Notification(self, **kwargs)
```

Custom init to handle validation before dataclass assigns values

## Sending & updating

### `cancel`

```python
Notification.cancel(self, _id=0)
```

Removes a Notification instance from tray

**Parameters**

- `_id` — not required uses Notification instance id as default

### `cancelAll`

```python
Notification.cancelAll()
```

Removes all app Notifications from tray

### `isInTray`

```python
Notification.isInTray(self) -> bool
```

Check whether this notification is currently present in the system tray.

Android 6+.

**Returns:** True if the notification is active in the tray, otherwise False.

### `refresh`

```python
Notification.refresh(self)
```

TO apply new components on notification

### `send`

```python
Notification.send(self, silent: bool = False, persistent=False, close_on_click=True)
```

Sends notification

**Parameters**

- `silent` — True if you don't want to show briefly on screen
- `persistent` — True To not remove Notification When User hits clears All notifications button
- `close_on_click` — True if you want Notification to be removed when clicked

### `send_`

```python
Notification.send_(self, silent: bool = False, persistent=False, close_on_click=True)
```

Sends notification without checking for additional notification permission

**Parameters**

- `silent` — True if you don't want to show briefly on screen
- `persistent` — True To not remove Notification When User hits clears All notifications button
- `close_on_click` — True if you want Notification to be removed when clicked

### `updateMessage`

```python
Notification.updateMessage(self, new_message)
```

Changes Old Message

**Parameters**

- `new_message` — New Notification Message

### `updateTitle`

```python
Notification.updateTitle(self, new_title)
```

Changes Old Title

**Parameters**

- `new_title` — New Notification Title

## Content & styling

### `addLine`

```python
Notification.addLine(self, text: str)
```

### `isUsingCustom`

```python
Notification.isUsingCustom(self)
```

### `setBigPicture`

```python
Notification.setBigPicture(self, path)
```

set a Big Picture at the bottom

**Parameters**

- `path` — can be `Relative Path` or `URL`

### `setBigText`

```python
Notification.setBigText(self, body, title='', summary='')
```

Sets a big text for when drop down button is pressed

**Parameters**

- `body` — The big text that will be displayed
- `title` — The big text title
- `summary` — The big text summary

### `setColor`

```python
Notification.setColor(self, color: str)
```

Sets Notification accent color, visible change in SmallIcon color

**Parameters**

- `color` — str - red,pink,... (to be safe use hex code)

### `setData`

```python
Notification.setData(self, data_object: dict)
```

Set Optional data for notification

**Parameters**

- `data_object` —

### `setLargeIcon`

```python
Notification.setLargeIcon(self, path)
```

sets Large icon to the right

**Parameters**

- `path` — can be `Relative Path` or `URL`

### `setLines`

```python
Notification.setLines(self, lines: list)
```

Pass in a list of strings to be used for lines

### `setSmallIcon`

```python
Notification.setSmallIcon(self, path)
```

sets small icon to the top left

**Parameters**

- `path` — can be `Relative Path` or `URL`

### `setSubText`

```python
Notification.setSubText(self, text)
```

In android version 7+ text displays in header next to title,
While in lesser versions displays in third line of text, where progress-bar occupies

**Parameters**

- `text` — str for subtext

### `setWhen`

```python
Notification.setWhen(self, secs_ago)
```

Sets the notification's timestamp to a specified number of seconds in the past.

**Parameters**

- `secs_ago` — int or float The number of seconds ago the notification should appear to have been posted. For example, `60` means "1 minute ago", `3600` means "1 hour ago".

## Buttons & callbacks

### `addButton`

```python
Notification.addButton(self, text: str, on_release=None, receiver_name=None, action=None, dynamic: bool = False)
```

For adding action buttons

**Parameters**

- `text` — Text For Button
- `on_release` — function to be called when button is clicked
- `receiver_name` — receiver class name
- `action` — action for receiver
- `dynamic` — send the action as a package scoped broadcast instead of targeting a manifest receiver, so a receiver registered at runtime with `android.broadcast.BroadcastReceiver(..., actions=[action])` can receive it. Requires `action` to be a package scoped string. Takes precedence over `receiver_name` (which is then ignored with a warning).

### `removeButtons`

```python
Notification.removeButtons(self)
```

Removes all notification buttons

## Progress bars

### `removeProgressBar`

```python
Notification.removeProgressBar(self, message='', show_on_update=True, title: str = '', cooldown=0.5, _callback: Callable = None)
```

Removes Progress Bar from Notification

**Parameters**

- `message` — notification message. Defaults to 'last message'.
- `show_on_update` — To show notification briefly when progressbar removed. Defaults to True.
- `title` — notification title. Defaults to 'last title'.
- `cooldown` — Little Time to Wait before change actually reflects, to avoid android Ignoring Change, Defaults to 0.5secs
- `_callback` — function for when change actual happens

In-Built Delay of 0.5 sec According to Android Docs Don't Update Progressbar too Frequently

### `showInfiniteProgressBar`

```python
Notification.showInfiniteProgressBar(self)
```

Displays an (Infinite) progress Bar in Notification, that continues loading indefinitely.
Can be Removed By `removeProgressBar` Method

### `updateProgressBar`

```python
Notification.updateProgressBar(self, current_value: int, message: str = '', title: str = '', cooldown=0.5, _callback: Callable = None)
```

Updates progress bar current value

**Parameters**

- `current_value` — the value from progressbar current progress
- `message` — defaults to last message
- `title` — defaults to last title
- `cooldown` — Little Time to Wait before change actually reflects, to avoid android Ignoring Change, Defaults to 0.5secs
- `_callback` — function for when change actual happens

NOTE: There is a 0.5 sec delay for value change, if updating title,msg with progressbar frequently pass them in too to avoid update issues

## Channels

### `channelExists`

```python
Notification.channelExists(channel_id)
```

Checks if a notification channel exists

### `createChannel`

```python
Notification.createChannel(id, name: str, description='', importance: Literal['urgent', 'high', 'medium', 'low', 'none'] = 'urgent', res_sound_name=None, sound_path=None, vibrate=False)
```

Creates a user visible toggle button for specific notifications, Required For Android 8.0+

**Parameters**

- `id` — Used to send other notifications later through same channel.
- `name` — user-visible channel name.
- `description` — user-visible detail about channel (Not required defaults to empty str).
- `importance` — ['urgent', 'high', 'medium', 'low', 'none'] defaults to 'urgent' i.e. makes a sound and shows briefly
- `res_sound_name` — audio file name (without .wav or .mp3) locate in res/raw/
- `sound_path` — local file path or uri string
- `vibrate` — if channel notifications should vibrate or not

**Returns:** boolean if channel created

### `deleteAllChannel`

```python
Notification.deleteAllChannel()
```

Deletes all notification channel

**Returns:** amount deleted

### `deleteChannel`

```python
Notification.deleteChannel(channel_id)
```

Delete a Channel Matching channel_id

### `doChannelsExist`

```python
Notification.doChannelsExist(ids)
```

Uses list of IDs to check if channel exists
returns list of channels that don't exist

### `getChannels`

```python
Notification.getChannels() -> list[dict[str, typing.Any]]
```

Return all existing channels

## Sound & vibration

### `fVibrate`

```python
Notification.fVibrate()
```

Some Android devices have a setting to only vibrate on silent, If Vibration is a MUST called this.

### `setSound`

```python
Notification.setSound(self, res_sound_name=None, sound_path=None)
```

Sets sound for devices less than android 8 (For 8+ use createChannel)

**Parameters**

- `res_sound_name` — audio file name (without .wav or .mp3) locate in res/raw/
- `sound_path` — local file path or uri string

### `setVibrate`

```python
Notification.setVibrate(self, pattern=None)
```

Set the vibration pattern for the notification (Android API < 26 only).

On devices running Android versions prior to 8.0 (Oreo),
vibration is configured directly on the notification builder.
This method is ignored on API 26+ where NotificationChannel
controls vibration behavior.

**Parameters**

- `pattern` — 
- `A` —  [delay, vibrate, pause, vibrate, ...].
 If not provided, the default pattern [0, 500] is used.

Example:
>>> self.setVibrate()
>>> self.setVibrate([0, 500, 200, 500])

## Behaviour & priority

### `setObeyUserClear`

```python
Notification.setObeyUserClear(self, state: bool)
```

Control whether the notification reappears when updated by the app
after the user clears it.

Android 6+.

### `setOnlyAlertOnce`

```python
Notification.setOnlyAlertOnce(self, state: bool)
```

### `setPriority`

```python
Notification.setPriority(self, importance: Literal['urgent', 'high', 'medium', 'low', 'none'])
```

For devices less than android 8

**Parameters**

- `importance` — ['urgent', 'high', 'medium', 'low', 'none'] defaults to 'urgent' i.e. makes a sound and shows briefly

## Foreground services & internals

### `fill_args`

```python
Notification.fill_args(self, silent: bool = False, persistent=False, close_on_click=True)
```

Name Makes More sense than start_building
Main use is for foreground service, bypassing .notify in .send method to let service.startForeground(...) send it

### `start_building`

```python
Notification.start_building(self, silent: bool = False, persistent=False, close_on_click=True)
```

### `start_foreground_service`

```python
Notification.start_foreground_service(self, service_types: list[str] | None = None)
```

Start a foreground service and show this notification.

Call this from within a running Android service.

**Parameters**

- `service_types` — Android foreground service types, for example ["mediaPlayback"] or ["location", "microphone"]. If None, the types declared in the manifest are used.

Note:
Each type must also be declared on the service in the manifest.
Android 14+ requires the matching permission too, such as
FOREGROUND_SERVICE_MEDIA_PLAYBACK.

Example:
>>> notification = Notification(title="Starting Audio Service...")
>>> notification.start_foreground_service(service_types=["mediaPlayback"])

### `validate_args`

```python
Notification.validate_args(self, inputted_kwargs)
```

Check for unexpected arguments and suggest corrections before Python validation

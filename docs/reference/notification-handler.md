# NotificationHandler

Handles permission prompts, click/open state, and notification callback payloads.

### `asks_permission`

```python
NotificationHandler.asks_permission(callback=None)
```

Ask for permission to send notifications if needed.
Passes True to callback if access granted

### `bindNotifyListener`

```python
NotificationHandler.bindNotifyListener()
```

This Creates a Listener for All Notification Clicks and Functions

### `get_name`

```python
NotificationHandler.get_name(on_start=False)
```

Returns name or id str for Clicked Notification.

### `has_permission`

```python
NotificationHandler.has_permission()
```

Checks if device has permission to send notifications
returns True if device has permission

### `unbindNotifyListener`

```python
NotificationHandler.unbindNotifyListener()
```

Removes Listener for Notifications Click


# Utilities

## `send_notification`

```python
send_notification(title: str, message: str = '', style=None, img_path=None, channel_name='Default Channel', channel_id: str = 'default_channel', custom_app_icon_path='', big_picture_path='', large_icon_path='', big_text='', lines='')
```

Send a notification on Android.

**Parameters**

- `title` — Title of the notification.
- `message` — Message body.
- `style` — deprecated.
- `img_path` — Path to the image resource.
- `channel_id` — Notification channel ID.(Default is lowercase channel name arg in lowercase)
- `channel_name` — Notification channel name.
- `custom_app_icon_path` — Path to the custom app icon.
- `big_picture_path` — Path to the big picture.
- `large_icon_path` — Path to the large icon.
- `big_text` — Str to the big text.
- `lines` — Str to the lines.

---

## `NotificationStyles` (deprecated)

Safely Adding Styles

### Constants

- `DEFAULT` = `'simple'`
- `PROGRESS` = `'progress'`
- `INBOX` = `'inbox'`
- `BIG_TEXT` = `'big_text'`
- `LARGE_ICON` = `'large_icon'`
- `BIG_PICTURE` = `'big_picture'`
- `BOTH_IMGS` = `'both_imgs'`

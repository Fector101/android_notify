# Media API

Media playback notification and helpers.

## MediaNotification

### Constructor

```python
MediaNotification(self, mediaController, on_next=None, on_previous=None)
```

### `refresh`

```python
MediaNotification.refresh(self, reapply_source_artwork=True)
```

Refresh the notification, keeping now-playing info in sync.

Re-applies title/artist/artwork and the MediaSession metadata before
re-posting, so a refresh (play/pause, transport, setNext/setPrev, or a
track change via setTitle/setArtist/setNowPlaying) can never surface
stale track info.

### `release`

```python
MediaNotification.release(self)
```

Clean up resources when the app shuts down.

Final teardown: call it once from `App.on_stop()`. `MediaNotification`
is a singleton that keeps a single `MediaSession` for the whole app and
intentionally does not recreate it on later constructions, so releasing
between tracks would leave the next track with a dead session (controls
and lock-screen stop working). Only the sound player is swapped per track.

### `setArtist`

```python
MediaNotification.setArtist(self, artist: str)
```

### `setLargeIcon`

```python
MediaNotification.setLargeIcon(self, music_path=None, img_path=None)
```

### `setMediaController`

```python
MediaNotification.setMediaController(self, sound_load_instance: object) -> None
```

### `setNext`

```python
MediaNotification.setNext(self, callback)
```

Set the Next-track callback, or clear it with an explicit None.

### `setNowPlaying`

```python
MediaNotification.setNowPlaying(self, title: str, artist: str)
```

Atomically set and push the current track's title/artist.

Preferred over separate setTitle/setArtist on a track change: one
refresh (and one artwork decode) instead of two.

### `setPrev`

```python
MediaNotification.setPrev(self, callback)
```

Set the Previous-track callback, or clear it with an explicit None.

### `setTitle`

```python
MediaNotification.setTitle(self, title: str)
```

### `start_foreground_service`

```python
MediaNotification.start_foreground_service(self, service_types: list[str] | None = None)
```

Start a foreground service and show this notification.

Call this from within a running Android service.

If None, `["mediaPlayback"]` is used.

**Parameters**

- `service_types` — Android foreground service types, for example ["mediaPlayback"] or ["location", "microphone"].

Example:
>>> notification = MediaNotification(...)
>>> notification.start_foreground_service(service_types=["mediaPlayback"])

### `syncMediaSession`

```python
MediaNotification.syncMediaSession(self, *args)
```

This syncs notification Slider position and buttons with current Media state
This method doesn't require polling, that's auto handled by Android
Only call once when Media position or state changes by user action.

### `syncPlaybackState`

```python
MediaNotification.syncPlaybackState(self)
```

Refresh the notification for a controller whose playback changed.

Controllers that dispatch `state`/`on_seek` (e.g. `SoundLoader`)
update the notification automatically. Call this after your own code
starts, pauses or seeks a media controller that does not dispatch those
events - including once when your custom player becomes ready, so the
notification can be built.


## SoundLoader

### Constructor

```python
SoundLoader(self, **kwargs)
```

### `get_pos`

```python
SoundLoader.get_pos(self)
```

Get current playback position in seconds.

### `load`

```python
SoundLoader.load(source, use_path=False)
```

Load a source into the shared MediaPlayer.

**Parameters**

- `source` — an absolute file path or a `content://` URI.
- `use_path` — force the file-path datasource logic even when the source looks like a content URI. Defaults to False, in which case `content://` sources are opened through the resolver (scoped storage safe).
fails.

**Returns:** the shared `SoundLoader` instance, or `None` if loading

### `on_complete`

```python
SoundLoader.on_complete(self, player)
```

### `on_load`

```python
SoundLoader.on_load(self, player)
```

### `on_pause`

```python
SoundLoader.on_pause(self, player)
```

### `on_play`

```python
SoundLoader.on_play(self, player)
```

### `on_player_complete`

```python
SoundLoader.on_player_complete(self)
```

Called by CompletionListener when the track reaches its end.

### `on_player_error`

```python
SoundLoader.on_player_error(self, what, extra)
```

Called by ErrorListener so player errors don't fake a completion.

### `on_player_ready`

```python
SoundLoader.on_player_ready(self)
```

Called by PlayerReadyListener when MediaPlayer is ready.

### `on_seek`

```python
SoundLoader.on_seek(self, player)
```

### `on_stop`

```python
SoundLoader.on_stop(self, player)
```

### `pause`

```python
SoundLoader.pause(self)
```

Pause playback.

### `play`

```python
SoundLoader.play(self)
```

Resume playback.

### `seek`

```python
SoundLoader.seek(self, position)
```

Seek to a position (sec = seconds from start).

### `stop`

```python
SoundLoader.stop(self)
```

### `unload`

```python
SoundLoader.unload(self)
```

Unload the file from memory.


## MediaPermissionHandler

### `ask_permission_to_access_audio_files`

```python
MediaPermissionHandler.ask_permission_to_access_audio_files(callback=None)
```

Asks permission to read the audio files

### `has_permission_to_access_audio_files`

```python
MediaPermissionHandler.has_permission_to_access_audio_files()
```

Checks if app has permission to read the audio files

**Returns:** True if it's allowed, False otherwise

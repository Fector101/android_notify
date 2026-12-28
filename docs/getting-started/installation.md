# Installation

## Kivy apps

In your **`buildozer.spec`** file, ensure you include the following:

```ini
# Add requirements list
requirements = python3, kivy, pyjnius, android-notify

# Add permission for notifications
android.permissions = POST_NOTIFICATIONS
```

## Flet apps

In your `pyproject.toml` file, ensure you include the following:

```toml
[tool.flet.android]
dependencies = [
  "pyjnius", "android-notify"
]

[tool.flet.android.permission]
"android.permission.POST_NOTIFICATIONS" = true
```

See an example of a [complete flet pyproject.toml](https://github.com/Fector101/flet-app/blob/main/pyproject.toml).

## On Pydroid 3

The [Pydroid 3](https://play.google.com/store/apps/details?id=ru.iiec.pydroid3) mobile app lets you run Python code on Android, where some features can be tested.

In the pip section where you're asked to insert `Library name`, paste `android-notify`.

## Desktop

For IDE IntelliSense, the package can be installed via pip on a normal desktop Python:

```bash
pip install android_notify
android-notify -v
```

### `prune`

Clears old `android_notify` versions from your buildozer build folder, so a new version in `requirements` is installed fresh instead of reusing the stale one:

```bash
android-notify prune          # clear the current project's .buildozer
android-notify prune -p path  # point at a specific project directory
```

It scans the `build-arm64-v8a_armeabi-v7a/build/python-installs` and `.../dists` folders under `.buildozer/android/platform` for `android_notify*` entries, lists them, and deletes nothing without your `y`.

## Dev version

To use the latest development version from GitHub:

```ini
requirements = python3, kivy, pyjnius, https://github.com/Fector101/android_notify/archive/main.zip
```

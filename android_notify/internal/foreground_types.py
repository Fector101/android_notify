# service.startForeground() Can be called without the third argument "foreground_type" But,

# 1. the modern standard on Android
# startForeground(id, notification, foregroundServiceType) (or ServiceCompat.startForeground())
# android_notify allows users to create notification without AndroidX dependency so using `ServiceCompat` won't work

# 2. use ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST
# triggers permission checks for all declared types and crashes if any are missing.
# if the service uses location|camera both will be checked even if user wants one

# 3. For sensitive types (location, camera, microphone, health), 
# the user must already have granted the corresponding runtime permission before startForeground() is called,
# or the system will throw a SecurityException

# 4. Multi-purpose services
# If your manifest declares multiple types (e.g., location|mediaPlayback),
# passing only the active type at runtime (e.g., FOREGROUND_SERVICE_TYPE_LOCATION)
# avoids triggering runtime permission checks for features you aren't currently using.


from android_notify.internal.java_classes import BuildVersion, _LazyJavaClass

ServiceInfo = _LazyJavaClass("ServiceInfo", "android.content.pm.ServiceInfo")


# android:foregroundServiceType was introduced in Android 10 (API level 29) and
# mandatory for foreground services starting in Android 14 (API level 34)
def parse_service_types(types: list[str]) -> int:
    """Convert foreground service type names to Android runtime flags."""
    sdk_int = BuildVersion.SDK_INT

    if sdk_int < 29:
        return 0

    if not types:
        return ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST

    foreground_type = 0

    for name in types:
        if not isinstance(name, str):
            continue

        match name.strip():
            case "manifest":
                return ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST
            case "connectedDevice":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE
            case "dataSync":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
            case "location":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION
            case "mediaPlayback":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK
            case "mediaProjection":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION
            case "phoneCall":
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_PHONE_CALL
            case "camera" if sdk_int >= 30:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA
            case "microphone" if sdk_int >= 30:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
            case "health" if sdk_int >= 34:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH
            case "remoteMessaging" if sdk_int >= 34:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_REMOTE_MESSAGING
            case "shortService" if sdk_int >= 34:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SHORT_SERVICE
            case "specialUse" if sdk_int >= 34:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE
            case "systemExempted" if sdk_int >= 34:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SYSTEM_EXEMPTED
            case "mediaProcessing" if sdk_int >= 35:
                foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROCESSING

    return foreground_type

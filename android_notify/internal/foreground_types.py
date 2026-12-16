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
def parse_service_types(types):
    """Convert foreground service type names to Android runtime flags."""
    sdk_int = BuildVersion.SDK_INT

    if sdk_int < 29:
        return 0

    if not types:
        return getattr(ServiceInfo, "FOREGROUND_SERVICE_TYPE_MANIFEST", 0)

    if isinstance(types, int):
        return types

    if isinstance(types, str):
        names = types.replace("|", ",").replace(";", ",").replace(" ", ",").split(",")
    elif isinstance(types, (list, tuple, set)):
        names = types
    else:
        return 0

    data = {
        "connectedDevice": ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE,
        "dataSync": ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC,
        "location": ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION,
        "mediaPlayback": ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK,
        "mediaProjection": ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION,
        "phoneCall": ServiceInfo.FOREGROUND_SERVICE_TYPE_PHONE_CALL,
        "camera": ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA if sdk_int >= 30 else 0,
        "microphone": ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE if sdk_int >= 30 else 0,
        "health": ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH if sdk_int >= 34 else 0,
        "remoteMessaging": ServiceInfo.FOREGROUND_SERVICE_TYPE_REMOTE_MESSAGING if sdk_int >= 34 else 0,
        "shortService": ServiceInfo.FOREGROUND_SERVICE_TYPE_SHORT_SERVICE if sdk_int >= 34 else 0,
        "specialUse": ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE if sdk_int >= 34 else 0,
        "systemExempted": ServiceInfo.FOREGROUND_SERVICE_TYPE_SYSTEM_EXEMPTED if sdk_int >= 34 else 0,
        "mediaProcessing": ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROCESSING if sdk_int >= 35 else 0,
    }

    foreground_type = 0
    for name in names:
        if not isinstance(name, str):
            continue
        name = name.strip()
        if name == "manifest":
            return getattr(ServiceInfo, "FOREGROUND_SERVICE_TYPE_MANIFEST", 0)
        foreground_type |= data.get(name, 0)

    return foreground_type
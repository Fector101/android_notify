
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


from android_notify.internal.logger import logger
from android_notify.internal.java_classes import BuildVersion, _LazyJavaClass
from android_notify.config import get_python_service



# android:foregroundServiceType was introduced in Android 10 (API level 29) and
# mandatory for foreground services starting in Android 14 (API level 34)
def parse_service_types(service_types: list[str]) -> int:
    """Convert foreground service type names to Android runtime flags."""
    ServiceInfo = _LazyJavaClass("ServiceInfo", "android.content.pm.ServiceInfo")
    sdk_int = BuildVersion.SDK_INT

    if sdk_int < 29:
        logger.debug("foreground_type: Android SDK < 29, foregroundServiceType not supported")
        return 0

    if not service_types:
        logger.debug("foreground_type: No foregroundServiceType specified, using ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST")
        return ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST

    foreground_type = 0

    for name in service_types:

        name = name.strip()

        if name == "manifest":
            logger.debug("foreground_type: Using ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST")
            return ServiceInfo.FOREGROUND_SERVICE_TYPE_MANIFEST
        elif name == "connectedDevice":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE
        elif name == "dataSync":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
        elif name == "location":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION
        elif name == "mediaPlayback":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK
        elif name == "mediaProjection":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION
        elif name == "phoneCall":
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_PHONE_CALL")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_PHONE_CALL
        elif name == "camera" and sdk_int >= 30:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA
        elif name == "microphone" and sdk_int >= 30:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
        elif name == "health" and sdk_int >= 34:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH
        elif name == "remoteMessaging" and sdk_int >= 34:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_REMOTE_MESSAGING")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_REMOTE_MESSAGING
        elif name == "shortService" and sdk_int >= 34:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_SHORT_SERVICE")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SHORT_SERVICE
        elif name == "specialUse" and sdk_int >= 34:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE
        elif name == "systemExempted" and sdk_int >= 34:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_SYSTEM_EXEMPTED")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_SYSTEM_EXEMPTED
        elif name == "mediaProcessing" and sdk_int >= 35:
            logger.debug("foreground_type: Attached ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROCESSING")
            foreground_type |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROCESSING
        else:
            logger.warning(f"foreground_type: ignoring unknown or unsupported type {name!r}")
    return foreground_type



def promote_service_to_foreground(notification_id, builder, service_types):
    """
    Example:
        >>> from android_notify import Notification
        >>> notification = Notification(title="Starting Service")
        >>> notification.start_foreground_service(service_types=["mediaPlayback"])
"""
    service = get_python_service()
    foreground_type = parse_service_types(service_types=service_types)

    if BuildVersion.SDK_INT < 29: # Android added foregroundServiceType in Android 10 (API level 29)
        service.startForeground(notification_id, builder.build())
    else:
        service.startForeground(notification_id, builder.build(), foreground_type)

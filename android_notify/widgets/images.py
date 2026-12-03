"""
For image related things
"""
import os

from android_notify.config import app_storage_path, on_flet_app, on_android_platform, get_python_activity_context, on_pydroid_app
from android_notify.internal.java_classes import autoclass, BitmapFactory, Uri, BuildVersion, Color, IconClass
from android_notify.internal.helper import get_package_path
from android_notify.internal.logger import logger


def get_img_absolute_path(relative_path):
    if not relative_path:
        logger.warning("Received empty path for image, returning None")
        return None
    app_folder = os.path.join(app_storage_path(), 'app')
    img_full_path = os.path.join(app_folder, relative_path) # /data/user/0/org.laner.lan_ft/files/app/assets/imgs/icon.png
    if not os.path.exists(img_full_path):
        logger.warning(f'Image: "{img_full_path}" Not Found, (Local images gotten from App Path)')
        try:
            logger.warning("These are the existing files in your app Folder:")
            print('[' + ', '.join(os.listdir(app_folder)) + ']')
        except Exception as could_not_get_files_in_path_error:
            logger.warning("Couldn't get Files in App Folder")
            logger.exception(f'Exception: {could_not_get_files_in_path_error}')
        return None
    return img_full_path
    # return get_bitmap_from_path(img_full_path)
    # TODO test with a badly written Image and catch error


def get_bitmap_from_url(url, callback):
    """Gets Bitmap from url

    Args:
        :param url: img url
        :param callback: function to be called after thread done, callback receives bitmap data as argument
    """
    logger.info("getting Bitmap from URL")
    try:
        URL = autoclass('java.net.URL')
        url = URL(url)
        connection = url.openConnection()
        connection.connect()
        input_stream = connection.getInputStream()
        bitmap = BitmapFactory.decodeStream(input_stream)
        input_stream.close()
        if bitmap:
            callback(bitmap)
        else:
            callback(None)
            logger.error('No Bitmap gotten from URL')
    except Exception as failed_to_get_bitmap_from_url:
        callback(None)
        # TODO get all types of JAVA Error that can fail here
        logger.exception(failed_to_get_bitmap_from_url)


def get_bitmap_from_path(img_full_path):
    """
    Gets bitmap from path
    :return: Bitmap if successful, else False
    """
    if not img_full_path:
        logger.warning("No image path provided")
        return False
    context = get_python_activity_context()
    try:
        uri = Uri.parse(f"file://{img_full_path}")
        return BitmapFactory.decodeStream(context.getContentResolver().openInputStream(uri))
    except Exception as extracting_bitmap_frm_path_error:
        logger.exception(extracting_bitmap_frm_path_error)
        return False

def extract_package_resource(package, resource_path):
    """
    Extract a package resource to Android application storage.

    Works with both normal filesystem packages and packages
    stored inside ZIP files such as Flet's sitepackages.zip.
    """
    from importlib.resources import files

    resource = files(package).joinpath(*resource_path.split("/"))

    output_dir = os.path.join(
        app_storage_path(),
        package,
    )

    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(
        output_dir,
        *resource_path.split("/"),
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    if not os.path.exists(output_path):
        with open(output_path, "wb") as f:
            f.write(resource.read_bytes())

    return output_path

def icon_finder(icon_name):
    """Get the full path to an icon file."""
    try:
        return extract_package_resource(
            "android_notify",
            f"fallback-icons/{icon_name}",
        )
    except Exception as error:
        logger.exception(
            f"Couldn't find fallback icon {icon_name}: {error}"
        )
        package_dir = get_package_path()
        return os.path.join(package_dir, "fallback-icons", icon_name)
        

def set_default_small_icon(builder):
    context = get_python_activity_context()
    builder.setSmallIcon(context.getApplicationInfo().icon)


def get_default_icon_path():
    """Path of the app icon used by notifications, per host app."""
    fallback_icon_path = icon_finder("kivy-appicon.png")
    if on_flet_app():
        fallback_icon_path = icon_finder("flet-appicon.png")
    elif on_pydroid_app():
        fallback_icon_path = icon_finder("pydroid3-appicon.png")
    return fallback_icon_path


def find_and_set_default_icon(builder):
    """
    Logic for finding small icon
    """
    fallback_icon_path = get_default_icon_path()
    successful = set_small_icon_from_path(image_absolute_path=fallback_icon_path, builder=builder)
    if not successful:
        logger.warning("issue using fallback_appicon, using default icon...")
        set_default_small_icon(builder)


_default_large_icon_cache = None


def get_default_large_icon():
    """Bitmap of the app icon, shown when a track has no embedded cover.

    The media notification reuses its builder for every track, so a track
    without art must replace the previous cover. Decoded once.
    """
    global _default_large_icon_cache
    if not on_android_platform():
        return None
    if _default_large_icon_cache is None:
        _default_large_icon_cache = False
        try:
            _default_large_icon_cache = get_bitmap_from_path(get_default_icon_path())
        except Exception as error:
            logger.warning(f"no fallback large icon: {error}")
    return _default_large_icon_cache or None


def set_small_icon_from_path(image_absolute_path, builder):
    """
    Uses Image Absolute path to set small icon
    :return: Boolean if icon was successfully set
    """
    bitmap = get_bitmap_from_path(image_absolute_path)
    if bitmap:
        result = set_small_icon_with_bitmap(bitmap, builder)
        return result
    return False


def set_small_icon_with_bitmap(bitmap, builder):
    """
    Uses Bitmap to set small icon
    :return: Boolean if icon was successfully set
    """
    if BuildVersion.SDK_INT < 23:
        logger.warning("Bitmap Insert as Icon Not available below Android 6")
        return False
    try:
        icon = IconClass.createWithBitmap(bitmap)
        builder.setSmallIcon(icon)
        return True
    except Exception as autoclass_icon_error:
        # TODO: Fix later, Music module only uses android base classes no androidx
        if "Invalid instance of 'androidx/core/graphics/drawable/IconCompat' passed for a 'android/graphics/drawable/Icon'" in str(autoclass_icon_error):
            try:
                builder.setSmallIcon(autoclass('android.graphics.drawable.Icon').createWithBitmap(bitmap))
                return True
            except Exception as autoclass_icon_error1:
                logger.exception(f"Couldn't find class to set custom icon_: {autoclass_icon_error1}")
        logger.exception(f"Couldn't find class to set custom icon: {autoclass_icon_error}")
        set_default_small_icon(builder)
        return False


def set_small_icon_color(builder, color: str):
    """
    Sets Notification accent color, visible change in SmallIcon color
    :param builder: Builder instance
    :param color:  str - red,pink,... (to be safe use hex code)
    """
    if on_android_platform():
        builder.setColor(Color.parseColor(color))
    logger.info(f'new notification icon color: {color}')

from android_notify.internal.logger import logger


# Users mediaController needs to fulfill, This my current easiest idea for an interface in python

class IMediaController:
    def __init__(self,media_controller_instance):
        self.instance = media_controller_instance

    @property
    def source(self):
        """
        This returns the current media source path
        """
        if not hasattr(self.instance, 'source'):
            logger.error(f"No source attribute was found in {self.instance}")
            return None
        return self.instance.source

    def play(self):
        """
        To play audio/video.
        """
        if not hasattr(self.instance, 'play'):
            logger.error(f"No play method was found in {self.instance}")
            return

        if self.state == "pause" and callable(getattr(self.instance, "resume", None)):
            # if a sound is paused in Kivy3
            # and play is called instead of resume the song snaps to seek = 0 because stop is called
            # (kivy.play() while state = "pause") == kivy.stop() -> seek resets -> plays from beginning
            self.instance.resume()
            return

        self.instance.play()

    def pause(self):
        """
        To pause audio/video.
        """
        if not hasattr(self.instance, 'pause'):
            logger.error(f"No pause method was found in {self.instance}")
            return
        self.instance.pause()

    def seek(self, pos:float):
        """
        pos: is the seconds to change current playing position of media
        """
        if not hasattr(self.instance, 'seek'):
            logger.error(f"No seek method was found in {self.instance}")
            return
        self.instance.seek(pos)

    def get_pos(self) -> float:
        """
        This returns the current media position in seconds
        """
        if not hasattr(self.instance, 'get_pos'):
            logger.error(f"No get_pos method was found in {self.instance}")
            return 0
        return self.instance.get_pos()

    @property
    def length(self) -> float:
        """
        This returns the current media length in seconds
        """
        # Read the getter exactly once: hasattr() would call it too, doubling
        # the work (and any side effects/logging) of every access.
        try:
            return self.instance.length
        except AttributeError:
            logger.error(f"No length property was found in {self.instance}")
            return 0

    @property
    def state(self) -> str:
        """
        This returns the current media length in seconds
        """
        if not hasattr(self.instance, 'state'):
            logger.error(f"No state property was found in {self.instance}")
            return ''
        return self.instance.state


# kivy3 has all the required methods and properties.
# from kivy.core.audio_output import SoundLoader

# sound = SoundLoader.load(source)
# sound.play()

# notification = MediaNotification(mediaController=sound)
# notification.setNowPlaying("Fabian", "Super dope song")

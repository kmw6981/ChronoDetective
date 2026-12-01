"""Timeline music and short sound effects for the demo."""

from pathlib import Path

from pico2d import load_music, load_wav


AUDIO_DIR = Path(__file__).resolve().parent / "assets"


class AudioManager:
    MUSIC_VOLUME = 36
    EFFECT_VOLUME = 58
    MUSIC_FADE_SECONDS = 0.4

    def __init__(self):
        self.music = {}
        self.switch_sound = None
        self.blocked_sound = None
        self.current_state = None
        self.current_track = None
        self.fade_elapsed = 0.0
        self.enabled = False
        try:
            self.music = {
                "PAST": load_music(str(AUDIO_DIR / "bgm_past.wav")),
                "PRESENT": load_music(str(AUDIO_DIR / "bgm_present.wav")),
            }
            self.switch_sound = load_wav(str(AUDIO_DIR / "sfx_clock_rewind.wav"))
            self.blocked_sound = load_wav(str(AUDIO_DIR / "sfx_time_reject.wav"))
            self.switch_sound.set_volume(self.EFFECT_VOLUME)
            self.blocked_sound.set_volume(self.EFFECT_VOLUME)
            self.enabled = True
        except (IOError, OSError) as error:
            print(f"Audio disabled: {error}")

    def set_timeline(self, time_state):
        if not self.enabled or time_state == self.current_state:
            return
        if self.current_track is not None:
            self.current_track.stop()
        self.current_track = self.music.get(time_state)
        if self.current_track is None:
            return
        self.fade_elapsed = 0.0
        self.current_track.set_volume(0)
        self.current_track.repeat_play()
        self.current_state = time_state

    def update(self, dt):
        if not self.enabled or self.current_track is None:
            return
        self.fade_elapsed = min(self.MUSIC_FADE_SECONDS, self.fade_elapsed + dt)
        blend = self.fade_elapsed / self.MUSIC_FADE_SECONDS
        self.current_track.set_volume(round(self.MUSIC_VOLUME * blend))

    def play_time_shift(self):
        if self.enabled and self.switch_sound is not None:
            self.switch_sound.play()

    def play_blocked(self):
        if self.enabled and self.blocked_sound is not None:
            self.blocked_sound.play()

    def stop(self):
        if self.current_track is not None:
            self.current_track.stop()
            self.current_track = None
            self.current_state = None

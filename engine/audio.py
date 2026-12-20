"""Audio playback backed exclusively by files shipped in assets/sound.

No tones, synthesized ambience, generated WAV files, or external audio are used.
"""
from pathlib import Path
import pygame
from engine.assets import ASSET


class Audio:
    def __init__(self, settings=None):
        settings = settings or {}
        self.enabled = pygame.mixer.get_init() is not None
        self.music_enabled = bool(settings.get('music_enabled', True))
        self.sfx_enabled = bool(settings.get('sfx_enabled', True))
        self.music_volume = self._volume(settings.get('music_volume', 0.42))
        self.sfx_volume = self._volume(settings.get('sfx_volume', 0.75))
        self.music_track = None
        self.paused = False
        self.duck = 1.0
        self._sound_cache = {}
        # Three tracks were supplied: start.ogg is the title theme (menus),
        # main.ogg loops during play, win.ogg is the one-shot victory jingle.
        self._music_files = {
            'menu': ASSET / 'sound' / 'start.ogg',
            1: ASSET / 'sound' / 'main.ogg',
            2: ASSET / 'sound' / 'main.ogg',
            3: ASSET / 'sound' / 'main.ogg',
        }
        self._victory_file = ASSET / 'sound' / 'win.ogg'

    @staticmethod
    def _volume(value):
        try:
            return max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return 0.0

    def set_music_volume(self, value):
        self.music_volume = self._volume(value)
        if self.enabled:
            pygame.mixer.music.set_volume(self.music_volume * self.duck)

    def set_music_duck(self, factor):
        """Temporarily lower the music (chapter 3 colour drain) without touching the saved volume."""
        factor = self._volume(factor)
        if abs(factor - self.duck) < 0.01:
            return
        self.duck = factor
        if self.enabled:
            pygame.mixer.music.set_volume(self.music_volume * self.duck)

    def pause_music(self):
        if self.enabled and self.music_track and not self.paused:
            pygame.mixer.music.pause()
            self.paused = True

    def resume_music(self):
        if self.enabled and self.paused:
            pygame.mixer.music.unpause()
        self.paused = False

    def set_sfx_volume(self, value):
        self.sfx_volume = self._volume(value)
        # Apply only to cached effect channels; music volume is untouched.
        for sound in self._sound_cache.values():
            sound.set_volume(self.sfx_volume)

    def set_music_enabled(self, enabled):
        self.music_enabled = bool(enabled)
        if not self.music_enabled:
            self.stop_music()

    def set_sfx_enabled(self, enabled):
        self.sfx_enabled = bool(enabled)

    def music(self, stage):
        if not self.enabled or not self.music_enabled:
            return
        key = stage if stage == 'menu' else int(stage)
        path = self._music_files.get(key, self._music_files[1])
        if self.music_track == str(path) and (pygame.mixer.music.get_busy() or self.paused):
            return
        self.paused = False
        candidates = [path, path.with_suffix('.mp3')]
        pygame.mixer.music.stop()
        for candidate in candidates:
            if not candidate.is_file():
                continue
            try:
                pygame.mixer.music.load(str(candidate))
                pygame.mixer.music.set_volume(self.music_volume * self.duck)
                pygame.mixer.music.play(-1)
                self.music_track = str(path)
                return
            except pygame.error:
                continue
        self.music_track = None

    def stop_music(self):
        if self.enabled:
            pygame.mixer.music.stop()
        self.music_track = None
        self.paused = False

    def play_file(self, name):
        """Play a supplied one-shot file; cache it after the first load."""
        if not self.enabled or not self.sfx_enabled:
            return
        allowed = {'win.ogg': self._victory_file, 'win.mp3': ASSET / 'sound' / 'win.mp3'}
        path = allowed.get(name)
        if path is None or not path.is_file():
            return
        key = str(path)
        sound = self._sound_cache.get(key)
        if sound is None:
            try:
                sound = pygame.mixer.Sound(key)
            except pygame.error:
                return
            self._sound_cache[key] = sound
        sound.set_volume(self.sfx_volume)
        sound.play()

    def event(self, _name):
        """Gameplay event hook (jump, land, collect...). Silent: the sound folder has
        no effect files for these events, and sounds are never synthesized."""
        return

    def toggle(self):
        """Backward-compatible alias for toggling music only."""
        self.set_music_enabled(not self.music_enabled)

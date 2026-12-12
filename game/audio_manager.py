"""Audio: music (looped, cross-faded), SFX and ambient loops. Fails silent if no audio device."""
import os
import pygame
from . import config


class AudioManager:
    def __init__(self, settings):
        self.settings = settings
        self.ok = False
        self._sfx = {}; self._amb = {}
        self.current_music = None
        self.amb_channels = {}; self.amb_levels = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(22050, -16, 1, 512)
                pygame.mixer.init()
            pygame.mixer.set_num_channels(24)
            self.ok = True
        except pygame.error:
            self.ok = False

    # volumes ------------------------------------------------------------
    def _v(self, kind):
        return self.settings["master"] * self.settings[kind]

    def apply_volumes(self):
        if not self.ok: return
        pygame.mixer.music.set_volume(self._v("music"))
        for name, ch in self.amb_channels.items():
            ch.set_volume(self._v("sfx") * 0.5 * self.amb_levels.get(name, 1.0))

    # sfx ----------------------------------------------------------------
    def _load(self, cache, folder, name):
        if name not in cache:
            p = os.path.join(config.ASSET_DIR, "audio", folder, name + ".wav")
            try:
                cache[name] = pygame.mixer.Sound(p)
            except (pygame.error, FileNotFoundError):
                cache[name] = None
        return cache[name]

    def play(self, name, vol=1.0):
        if not self.ok: return
        s = self._load(self._sfx, "sfx", name)
        if s:
            s.set_volume(min(1.0, self._v("sfx") * vol)); s.play()

    # music --------------------------------------------------------------
    def music(self, name, fade_ms=600):
        if not self.ok or name == self.current_music: return
        self.current_music = name
        p = os.path.join(config.ASSET_DIR, "audio", "music", name + ".wav")
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.fadeout(250)
            pygame.mixer.music.load(p)
            pygame.mixer.music.set_volume(self._v("music"))
            pygame.mixer.music.play(-1, fade_ms=fade_ms)
        except pygame.error:
            self.current_music = None

    def stop_music(self):
        if self.ok:
            pygame.mixer.music.fadeout(400)
        self.current_music = None

    # ambient ------------------------------------------------------------
    def ambient(self, names):
        """names: dict name->level (0..1). Starts/stops loops to match."""
        if not self.ok: return
        for n in list(self.amb_channels):
            if n not in names:
                self.amb_channels[n].fadeout(400); del self.amb_channels[n]
        for n, lvl in names.items():
            if n in self.amb_channels: continue
            snd = self._load(self._amb, "ambient", n)
            if snd:
                ch = snd.play(-1, fade_ms=500)
                if ch:
                    self.amb_levels[n] = lvl
                    ch.set_volume(self._v("sfx") * 0.5 * lvl)
                    self.amb_channels[n] = ch

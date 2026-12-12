"""Game: window, virtual-resolution scaling, fixed-timestep main loop, scene + transition orchestration."""
import os, sys
import pygame
from . import config
from .asset_manager import AssetManager
from .audio_manager import AudioManager
from .input_manager import InputManager
from .save_manager import SaveManager
from .scene_manager import SceneManager
from .transitions import Transition
from ui.typography import Typography


class Game:
    def __init__(self, headless=False, save_directory=None):
        self.headless = headless
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption(f"{config.TITLE}")
        self.save = SaveManager(save_directory)
        self.settings = self.save.settings
        self.window = None
        self.apply_display()
        self.virtual = pygame.Surface((config.VIRTUAL_W, config.VIRTUAL_H)).convert()
        self.assets = AssetManager()
        self.typo = Typography(self.assets)
        self.audio = AudioManager(self.settings); self.audio.apply_volumes()
        self.input = InputManager(self.settings["bindings"])
        self.scenes = SceneManager()
        import json
        with open(os.path.join(config.DATA_DIR, 'story', 'story.json'), 'r', encoding='utf-8') as f:
            self.story = json.load(f)
        self.seen_intros = set()
        self.transition = None
        self.clock = pygame.time.Clock()
        self.running = True
        self.time = 0.0
        self.fps = 60.0
        self.show_fps = False
        self._scale = 1.0; self._offset = (0, 0)
        try:
            icon = self.assets.image("graffiti/tag_kite_small.png")
            pygame.display.set_icon(icon)
        except Exception:
            pass

    # ------------------------------------------------------------ display
    def apply_display(self):
        s = self.settings
        flags = pygame.RESIZABLE
        try:
            if s["fullscreen"]:
                self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                scale = int(s["scale"]) if str(s["scale"]).isdigit() else 2
                self.window = pygame.display.set_mode((config.VIRTUAL_W * scale, config.VIRTUAL_H * scale), flags)
        except pygame.error:
            self.window = pygame.display.set_mode((config.VIRTUAL_W * 2, config.VIRTUAL_H * 2), flags)

    def toggle_fullscreen(self):
        self.settings["fullscreen"] = not self.settings["fullscreen"]
        self.apply_display(); self.save.save_settings()

    def apply_settings(self):
        self.input.set_bindings(self.settings["bindings"])
        self.audio.apply_volumes()
        self.apply_display()
        self.save.save_settings()

    def _layout(self):
        w, h = self.window.get_size()
        sc = min(w / config.VIRTUAL_W, h / config.VIRTUAL_H)
        if self.settings.get("integer_scaling", True) and sc >= 1:
            sc = int(sc)
        tw, th = int(config.VIRTUAL_W * sc), int(config.VIRTUAL_H * sc)
        self._scale = sc; self._offset = ((w - tw) // 2, (h - th) // 2); self._size = (tw, th)

    def to_virtual(self, pos):
        return ((pos[0] - self._offset[0]) / self._scale, (pos[1] - self._offset[1]) / self._scale)

    def present(self):
        self._layout()
        self.window.fill((0, 0, 0))
        if self._size == self.virtual.get_size():
            self.window.blit(self.virtual, self._offset)
        else:
            pygame.transform.scale(self.virtual, self._size, self.window.subsurface((*self._offset, *self._size)))
        pygame.display.flip()

    # ------------------------------------------------------------ scene helpers
    def change_scene(self, make_scene, kind="wipe", duration=0.6, replace=True):
        """Transition covering the screen, swapping scenes at the midpoint."""
        def swap():
            sc = make_scene()
            if replace: self.scenes.replace(sc)
            else: self.scenes.push(sc)
        self.audio.play("transition", 0.6)
        self.transition = Transition(kind, duration, on_mid=swap)

    def quit(self):
        self.running = False

    # ------------------------------------------------------------ loop
    def handle_events(self):
        self.input.begin_frame()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False; continue
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                self.toggle_fullscreen(); continue
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F3:
                self.show_fps = not self.show_fps
            if ev.type == pygame.VIDEORESIZE and not self.settings["fullscreen"]:
                pass
            self.input.feed(ev)
            if self.transition is None and self.scenes.current:
                self.scenes.current.handle_event(ev)

    def update(self, dt):
        self.time += dt
        if self.transition:
            self.transition.update(dt)
            if self.transition.done: self.transition = None
        if self.scenes.current:
            self.scenes.current.update(dt)

    def draw(self):
        self.scenes.draw(self.virtual)
        if self.transition: self.transition.draw(self.virtual)
        if self.show_fps:
            self.typo.draw(self.virtual, f"{self.fps:.0f} FPS", (config.VIRTUAL_W - 4, config.VIRTUAL_H - 12), ("DejaVuSans-Bold.ttf", 8), (120, 255, 120), align="right")
        self.present()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(config.FPS) / 1000.0, 0.1)
            self.fps = self.clock.get_fps() or 60.0
            self.handle_events()
            self.update(dt)
            self.draw()
        self.shutdown()

    def run_frames(self, n, dt=1 / 60):
        """Headless stepping used by tests."""
        for _ in range(n):
            self.handle_events(); self.update(dt); self.draw()

    def shutdown(self):
        self.save.save(); self.save.save_settings()
        pygame.quit()

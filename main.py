"""Application entry point for the interactive solar terms picture book."""

from __future__ import annotations

import os
import sys
import traceback

import pygame 

from modules.ending_scene import EndingScene
from modules.home_scene import HomeScene
from modules.intro_scene import IntroScene
from modules.music_manager import MusicManager
from modules.scene import SceneManager
from modules.scaling import ScalingManager
from modules.season_manager import SeasonManager
from modules.term_scene import TermScene


TITLE = "节气欢乐汇：探寻节气里的传统节日与四时生活"
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60


def resource_path(relative: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative)


class App:
    SCENE_INTRO = "intro"
    SCENE_HOME = "home"
    SCENE_TERM = "term"
    SCENE_ENDING = "ending"

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)

        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        self.scaling = ScalingManager(self.window)
        self.clock = pygame.time.Clock()
        self.running = True
        self.visited_terms: set[str] = set()

        data_dir = resource_path("data")
        self.season_manager = SeasonManager(
            os.path.join(data_dir, "terms.json"),
            os.path.join(data_dir, "season.json"),
        )
        self.music_manager = MusicManager(os.path.join(data_dir, "music.json"))
        self.sound = self.music_manager

        self.scene_manager = SceneManager()
        self.scene_manager.app = self

        self.intro = IntroScene(self.scene_manager)
        self.home = HomeScene(self.scene_manager)
        self.term = TermScene(self.scene_manager, self.season_manager, self.music_manager)
        self.ending = EndingScene(self.scene_manager)

        self.scene_manager.register(self.SCENE_INTRO, self.intro)
        self.scene_manager.register(self.SCENE_HOME, self.home)
        self.scene_manager.register(self.SCENE_TERM, self.term)
        self.scene_manager.register(self.SCENE_ENDING, self.ending)
        self.scene_manager.switch(self.SCENE_INTRO)
        self.scene_manager.apply_pending()

    def mark_visited(self, term_id: str) -> None:
        self.visited_terms.add(term_id)

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self._handle_events()
            self._update(dt)
            self._draw()
            self.music_manager.update(dt)
        self.music_manager.stop_music()
        pygame.quit()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if event.type == pygame.VIDEORESIZE:
                self.scaling.on_resize(event.size)
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.scaling.toggle_fullscreen()
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.scene_manager.current_name == self.SCENE_HOME:
                self.running = False
                return

            action = self.scene_manager.handle_event(event)
            if action:
                self.scene_manager.switch(action)
                self.scene_manager.apply_pending()

    def _update(self, dt: float) -> None:
        self.scene_manager.update(dt)

    def _draw(self) -> None:
        surface = self.scaling.logical_surface
        surface.fill((246, 239, 222))
        self.scene_manager.draw(surface)
        self.scaling.blit_to_window()
        pygame.display.flip()


def main() -> None:
    try:
        App().run()
    except KeyboardInterrupt:
        pass
    except Exception:
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
"""开场四季变化动画。"""

from __future__ import annotations

from typing import Optional

import pygame

from modules.animation import ease_in_out_sine, clamp01
from modules.painter import draw_mountains, draw_tree, draw_water, PALETTE
from modules.scene import Scene
from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH
from modules.text import CenterTextRenderer


class IntroScene(Scene):
    """春→夏→秋→冬，最后显示标题。"""

    SEASONS = ["spring", "summer", "autumn", "winter"]
    SEASON_NAMES = ["春", "夏", "秋", "冬"]
    SEASON_DURATION = 1.8
    TITLE_DELAY = 0.5

    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.text = CenterTextRenderer()
        self.time = 0.0
        self.phase = "seasons"
        self.done = False

    def on_enter(self, **kwargs) -> None:
        self.time = 0.0
        self.phase = "seasons"
        self.done = False
        sound = self.manager.app.sound
        sound.play_season("default")

    def update(self, dt: float) -> None:
        self.time += dt
        total_season_time = len(self.SEASONS) * self.SEASON_DURATION
        if self.phase == "seasons" and self.time > total_season_time:
            self.phase = "title"
            self.time = 0.0
        if self.phase == "title" and self.time > 4.0:
            self.done = True

    def draw(self, surface: pygame.Surface) -> None:
        if self.phase == "seasons":
            self._draw_seasons(surface)
        else:
            self._draw_title(surface)

        hint_alpha = int(120 + 80 * abs(pygame.time.get_ticks() % 2000 / 1000 - 1))
        self.text.draw_fading_text(surface, "点击任意处进入长卷", DESIGN_HEIGHT - 60, hint_alpha, self.text.small_font, (80, 70, 60))

    def _draw_seasons(self, surface: pygame.Surface) -> None:
        idx = min(int(self.time / self.SEASON_DURATION), len(self.SEASONS) - 1)
        local_t = (self.time - idx * self.SEASON_DURATION) / self.SEASON_DURATION
        season = self.SEASONS[idx]

        draw_mountains(surface, season)
        draw_water(surface, int(DESIGN_HEIGHT * 0.78))
        for i, sx in enumerate([300, 700, 1200, 1600]):
            draw_tree(surface, sx, int(DESIGN_HEIGHT * 0.76), 0.8 + i * 0.1, season, self.time * 0.5)

        alpha = int(255 * ease_in_out_sine(clamp01(local_t * 0.3)))
        fade_out = int(255 * (1 - clamp01((local_t - 0.7) / 0.3))) if local_t > 0.7 else 255
        show_alpha = min(alpha, fade_out)

        self.text.draw_fading_text(
            surface,
            self.SEASON_NAMES[idx],
            DESIGN_HEIGHT // 2 - 40,
            show_alpha,
            self.text.large_font,
            PALETTE["ink"],
        )

    def _draw_title(self, surface: pygame.Surface) -> None:
        draw_mountains(surface, "spring")
        draw_water(surface, int(DESIGN_HEIGHT * 0.78))
        t = self.time
        title_alpha = int(255 * ease_in_out_sine(clamp01(t / 1.2)))
        sub_alpha = int(255 * ease_in_out_sine(clamp01((t - 0.8) / 1.0))) if t > 0.8 else 0

        self.text.draw_fading_text(
            surface,
            "《节气欢乐汇》",
            DESIGN_HEIGHT // 2 - 30,
            title_alpha,
            self.text.large_font,
        )
        self.text.draw_fading_text(
            surface,
            "探寻节气里的传统节日与四时生活",
            DESIGN_HEIGHT // 2 + 40,
            sub_alpha,
            self.text.medium_font,
            (80, 70, 60),
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return "home"
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return "home"
        if self.done and event.type == pygame.MOUSEBUTTONDOWN:
            return "home"
        return None

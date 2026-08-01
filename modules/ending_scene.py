"""结束语场景。"""

from __future__ import annotations

from typing import Optional

import pygame

from modules.animation import ease_in_out_sine, clamp01, CloudLayer
from modules.painter import draw_mountains, draw_water, draw_tree
from modules.scene import Scene
from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH
from modules.text import CenterTextRenderer


class EndingScene(Scene):
    LINES = [
        "一年有四季，",
        "身体随自然变化。",
        "",
        "懂得观察自己，",
        "学会调整情绪。",
        "",
        "顺时而养心，",
        "健康快乐成长。",
    ]

    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.text = CenterTextRenderer()
        self.time = 0.0
        self.clouds = CloudLayer(3)

    def on_enter(self, **kwargs) -> None:
        self.time = 0.0
        self.manager.app.sound.play_season("winter")

    def update(self, dt: float) -> None:
        self.time += dt
        self.clouds.update(dt, DESIGN_WIDTH)

    def draw(self, surface: pygame.Surface) -> None:
        draw_mountains(surface, "winter")
        draw_water(surface, int(DESIGN_HEIGHT * 0.78))
        draw_tree(surface, 600, int(DESIGN_HEIGHT * 0.76), 1.0, "winter", self.time * 0.2)
        draw_tree(surface, 1300, int(DESIGN_HEIGHT * 0.76), 0.9, "winter", self.time * 0.2 + 1)

        cloud_s = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self.clouds.draw(cloud_s)
        surface.blit(cloud_s, (0, 0))

        overlay = pygame.Surface((DESIGN_WIDTH, DESIGN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((250, 245, 235, 60))
        surface.blit(overlay, (0, 0))

        start_y = 280
        for i, line in enumerate(self.LINES):
            if not line:
                continue
            delay = i * 0.6
            alpha = int(255 * ease_in_out_sine(clamp01((self.time - delay) / 1.0)))
            self.text.draw_fading_text(surface, line, start_y + i * 55, alpha, self.text.medium_font, (50, 42, 35))

        hint_alpha = int(100 + 80 * abs(pygame.time.get_ticks() % 2000 / 1000 - 1))
        self.text.draw_fading_text(surface, "点击返回长卷", DESIGN_HEIGHT - 80, hint_alpha, self.text.small_font, (90, 80, 70))

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return "home"
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            return "home"
        return None

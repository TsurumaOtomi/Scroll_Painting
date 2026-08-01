"""窗口自适应缩放与坐标映射。"""

from __future__ import annotations

import pygame


DESIGN_WIDTH = 1920
DESIGN_HEIGHT = 1080


class ScalingManager:
    """将逻辑设计坐标映射到实际窗口，支持等比缩放与全屏。"""

    def __init__(self, window: pygame.Surface) -> None:
        self.window = window
        self.logical_surface = pygame.Surface((DESIGN_WIDTH, DESIGN_HEIGHT))
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.fullscreen = False
        self._windowed_size = (1280, 720)
        self._recalculate()

    def _recalculate(self) -> None:
        win_w, win_h = self.window.get_size()
        scale_x = win_w / DESIGN_WIDTH
        scale_y = win_h / DESIGN_HEIGHT
        self.scale = min(scale_x, scale_y)
        rendered_w = int(DESIGN_WIDTH * self.scale)
        rendered_h = int(DESIGN_HEIGHT * self.scale)
        self.offset_x = (win_w - rendered_w) // 2
        self.offset_y = (win_h - rendered_h) // 2

    def on_resize(self, size: tuple[int, int]) -> None:
        self.window = pygame.display.set_mode(size, pygame.RESIZABLE)
        self._recalculate()

    def toggle_fullscreen(self) -> None:
        if self.fullscreen:
            self.window = pygame.display.set_mode(self._windowed_size, pygame.RESIZABLE)
            self.fullscreen = False
        else:
            self._windowed_size = self.window.get_size()
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.fullscreen = True
        self._recalculate()

    def screen_to_logical(self, pos: tuple[int, int]) -> tuple[int, int]:
        x, y = pos
        lx = (x - self.offset_x) / self.scale
        ly = (y - self.offset_y) / self.scale
        return int(lx), int(ly)

    def logical_to_screen_rect(self, rect: pygame.Rect) -> pygame.Rect:
        return pygame.Rect(
            int(rect.x * self.scale + self.offset_x),
            int(rect.y * self.scale + self.offset_y),
            int(rect.width * self.scale),
            int(rect.height * self.scale),
        )

    def blit_to_window(self) -> None:
        win_w, win_h = self.window.get_size()
        self.window.fill((18, 16, 14))
        scaled = pygame.transform.smoothscale(
            self.logical_surface,
            (int(DESIGN_WIDTH * self.scale), int(DESIGN_HEIGHT * self.scale)),
        )
        self.window.blit(scaled, (self.offset_x, self.offset_y))

    def point_in_logical(self, screen_pos: tuple[int, int], rect: pygame.Rect) -> bool:
        lx, ly = self.screen_to_logical(screen_pos)
        return rect.collidepoint(lx, ly)

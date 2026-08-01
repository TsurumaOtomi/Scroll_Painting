"""古风卷轴文字渲染与逐字显示。"""

from __future__ import annotations

import os
from typing import Optional

import pygame

from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH


def find_chinese_font(size: int, bold: bool = False) -> pygame.font.Font:
    """查找可用的中文字体。"""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base, "assets", "fonts", "SourceHanSerifSC-Regular.otf"),
        os.path.join(base, "assets", "fonts", "simhei.ttf"),
        os.path.join(base, "assets", "fonts", "msyh.ttc"),
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/STKAITI.TTF",
        "C:/Windows/Fonts/simkai.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                return pygame.font.Font(path, size)
            except (pygame.error, OSError):
                continue
    return pygame.font.SysFont("microsoftyahei,simhei,simsun", size, bold=bold)


class ScrollTextRenderer:
    """底部 20% 卷轴文字区。"""

    SCROLL_HEIGHT_RATIO = 0.20

    def __init__(self) -> None:
        self.title_font = find_chinese_font(42)
        self.body_font = find_chinese_font(28)
        self.small_font = find_chinese_font(22)
        self.visible_chars = 0
        self.fade_alpha = 0
        self.full_text = ""
        self.title = ""
        self.subtitle = ""
        self.char_speed = 18.0
        self._timer = 0.0
        self.active = False

    @property
    def scroll_rect(self) -> pygame.Rect:
        h = int(DESIGN_HEIGHT * self.SCROLL_HEIGHT_RATIO)
        return pygame.Rect(0, DESIGN_HEIGHT - h, DESIGN_WIDTH, h)

    @property
    def paint_rect(self) -> pygame.Rect:
        h = int(DESIGN_HEIGHT * self.SCROLL_HEIGHT_RATIO)
        return pygame.Rect(0, 0, DESIGN_WIDTH, DESIGN_HEIGHT - h)

    def set_content(self, title: str, body: str, emotion: str = "", method: str = "") -> None:
        self.title = title
        parts = [body]
        if emotion:
            parts.append(emotion)
        if method:
            parts.append(method)
        self.full_text = "\n".join(parts)
        self.subtitle = body
        self.visible_chars = 0
        self.fade_alpha = 0
        self._timer = 0.0
        self.active = True

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.fade_alpha = min(255, self.fade_alpha + dt * 120)
        self._timer += dt * self.char_speed
        total = len(self.full_text.replace("\n", ""))
        self.visible_chars = min(total, int(self._timer))

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return
        rect = self.scroll_rect
        scroll_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

        for i in range(rect.height):
            ratio = i / rect.height
            r = int(lerp_color(245, 230, ratio))
            g = int(lerp_color(235, 215, ratio))
            b = int(lerp_color(210, 185, ratio))
            a = int(200 * (self.fade_alpha / 255))
            pygame.draw.line(scroll_surf, (r, g, b, a), (0, i), (rect.width, i))

        pygame.draw.rect(scroll_surf, (120, 90, 60, int(80 * self.fade_alpha / 255)), scroll_surf.get_rect(), 2)
        inner = scroll_surf.get_rect().inflate(-40, -24)

        title_surf = self.title_font.render(self.title, True, (60, 45, 30))
        title_surf.set_alpha(int(self.fade_alpha))
        scroll_surf.blit(title_surf, (inner.x + 20, inner.y + 8))

        self._draw_typewriter(scroll_surf, inner)

        surface.blit(scroll_surf, rect.topleft)

    def _draw_typewriter(self, target: pygame.Surface, area: pygame.Rect) -> None:
        x, y = area.x + 20, area.y + 58
        line_height = 36
        char_index = 0
        max_width = area.width - 40

        for line in self.full_text.split("\n"):
            line_x = x
            for ch in line:
                if char_index >= self.visible_chars:
                    return
                char_surf = self.body_font.render(ch, True, (55, 42, 32))
                char_surf.set_alpha(int(self.fade_alpha * 0.95))
                if line_x + char_surf.get_width() > area.x + max_width:
                    line_x = x
                    y += line_height
                target.blit(char_surf, (line_x, y))
                line_x += char_surf.get_width()
                char_index += 1
            y += line_height


class CenterTextRenderer:
    """居中标题文字（开场/结束用）。"""

    def __init__(self) -> None:
        self.large_font = find_chinese_font(64)
        self.medium_font = find_chinese_font(36)
        self.small_font = find_chinese_font(28)

    def draw_fading_text(
        self,
        surface: pygame.Surface,
        text: str,
        y: int,
        alpha: int,
        font: Optional[pygame.font.Font] = None,
        color: tuple = (40, 35, 30),
    ) -> None:
        f = font or self.medium_font
        rendered = f.render(text, True, color)
        rendered.set_alpha(max(0, min(255, alpha)))
        rect = rendered.get_rect(center=(DESIGN_WIDTH // 2, y))
        surface.blit(rendered, rect)

    def draw_multiline(
        self,
        surface: pygame.Surface,
        lines: list[str],
        start_y: int,
        alpha: int,
        line_spacing: int = 50,
        font: Optional[pygame.font.Font] = None,
    ) -> None:
        f = font or self.small_font
        for i, line in enumerate(lines):
            self.draw_fading_text(surface, line, start_y + i * line_spacing, alpha, f)


def lerp_color(a: int, b: int, t: float) -> float:
    return a + (b - a) * t

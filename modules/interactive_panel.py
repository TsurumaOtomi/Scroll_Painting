from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

from modules.text import find_chinese_font


def _wrap_text(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        current = ""
        for ch in paragraph:
            trial = current + ch
            if not current or font.size(trial)[0] <= max_width:
                current = trial
            else:
                lines.append(current)
                current = ch
        if current:
            lines.append(current)
    return lines


@dataclass
class PanelSection:
    title: str
    lines: list[str]
    highlight_line: str | None = None


class WoodenButton:
    def __init__(self, rect: pygame.Rect, label: str, on_click: Callable[[], None], font: pygame.font.Font) -> None:
        self.rect = pygame.Rect(rect)
        self.label = label
        self.on_click = on_click
        self.font = font
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.on_click()
            return True
        return False

    def draw(self, surface: pygame.Surface, active: bool = False) -> None:
        fill = (174, 120, 68) if active else (155, 106, 55)
        edge = (104, 64, 28) if active else (88, 54, 24)
        highlight = (245, 217, 150) if active else ((221, 181, 111) if self.hovered else (188, 145, 80))
        shadow = (58, 38, 20)
        pygame.draw.rect(surface, shadow, self.rect.move(3, 4), border_radius=10)
        pygame.draw.rect(surface, fill, self.rect, border_radius=10)
        pygame.draw.rect(surface, highlight, self.rect.inflate(-8, -8), width=2, border_radius=8)
        pygame.draw.rect(surface, edge, self.rect, width=2, border_radius=10)
        text_color = (255, 245, 224) if active else (250, 238, 209)
        text = self.font.render(self.label, True, text_color)
        surface.blit(text, text.get_rect(center=self.rect.center))


class InteractivePanel:
    def __init__(self, season_manager, panel_rect: pygame.Rect, font: pygame.font.Font, *_args, **_kwargs) -> None:
        self.season_manager = season_manager
        self.rect = pygame.Rect(panel_rect)
        self.font = font
        self.title_font = find_chinese_font(25)
        self.small_font = find_chinese_font(23)
        self.mode = "term"
        self.current_term: dict = {}
        self.buttons: list[WoodenButton] = []
        self._build_buttons()

    def set_term(self, term_data: dict) -> None:
        self.current_term = term_data or {}
        self.mode = "term"

    def _build_buttons(self) -> None:
        left = 18
        top = 18
        width = self.rect.width - 36
        height = 60
        gap = 14
        labels = ["了解节气", "身体变化", "心情与调节"]
        callbacks = [self._show_term, self._show_body, self._show_mood]
        for idx, (label, callback) in enumerate(zip(labels, callbacks, strict=True)):
            btn_rect = pygame.Rect(left, top + idx * (height + gap), width, height)
            self.buttons.append(WoodenButton(btn_rect, label, callback, self.font))

    def _show_term(self) -> None:
        self.mode = "term"

    def _show_body(self) -> None:
        self.mode = "body"

    def _show_mood(self) -> None:
        self.mode = "mood"

    def _lines_from_term(self, key: str, fallback_key: str | None = None) -> list[str]:
        lines = self.current_term.get(key)
        if isinstance(lines, list) and lines:
            return [str(line) for line in lines]
        if fallback_key:
            value = self.current_term.get(fallback_key)
            if value:
                return [str(value)]
        return []

    def _section(self) -> PanelSection:
        season = self.current_term.get("season") or self.season_manager.get_current_season()
        if self.mode == "term":
            highlight = self.current_term.get("festival_highlight") if self.current_term.get("is_festival") else None
            return PanelSection(
                "了解节气",
                self._lines_from_term("term_lines", "scene"),
                highlight_line=highlight,
            )
        if self.mode == "body":
            return PanelSection(
                "身体变化",
                self._lines_from_term("body_lines", "body_change") or self._lines_from_term("body_lines", "body"),
            )
        return PanelSection(
            "心情与调节",
            self._lines_from_term("mood_lines", "emotion_change") or self._lines_from_term("mood_lines", "emotion"),
        )

    def update(self, dt: float) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type not in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            return False
        if not self.rect.collidepoint(event.pos):
            return False
        local_pos = (event.pos[0] - self.rect.x, event.pos[1] - self.rect.y)
        local_event = pygame.event.Event(event.type, {**event.dict, "pos": local_pos})
        for button in self.buttons:
            if button.handle_event(local_event):
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        base_rect = panel.get_rect()
        pygame.draw.rect(panel, (39, 27, 18, 208), base_rect, border_radius=18)
        inner_rect = base_rect.inflate(-12, -12)
        pygame.draw.rect(panel, (244, 234, 216, 238), inner_rect, border_radius=14)
        pygame.draw.rect(panel, (127, 96, 64, 160), inner_rect, width=2, border_radius=14)

        header_rect = pygame.Rect(18, 12, self.rect.width - 36, 46)
        pygame.draw.rect(panel, (110, 78, 46, 190), header_rect, border_radius=12)
        season = self.current_term.get("season") or self.season_manager.get_current_season()
        season_label = {
            "spring": "春 · 柔和生发",
            "summer": "夏 · 清凉舒展",
            "autumn": "秋 · 收敛沉静",
            "winter": "冬 · 蓄力安定",
        }.get(season, "四季流转")
        title = self.title_font.render(season_label, True, (255, 244, 224))
        panel.blit(title, (header_rect.x + 12, header_rect.y + 8))

        for button in self.buttons:
            button.draw(panel, active=self._button_active_mode(button.label))
        self._draw_section(panel, self._section())
        surface.blit(panel, self.rect.topleft)

    def _button_active_mode(self, label: str) -> bool:
        return (label == "了解节气" and self.mode == "term") or (label == "身体变化" and self.mode == "body") or (label == "心情与调节" and self.mode == "mood")

    def _draw_section(self, panel: pygame.Surface, section: PanelSection) -> None:
        content_top = 18 + 3 * 60 + 2 * 14 + 16
        content_rect = pygame.Rect(18, content_top, self.rect.width - 36, self.rect.height - content_top - 18)
        pygame.draw.rect(panel, (250, 246, 236, 225), content_rect, border_radius=12)
        pygame.draw.rect(panel, (160, 130, 94, 160), content_rect, width=1, border_radius=12)

        title = self.title_font.render(section.title, True, (119, 82, 48))
        panel.blit(title, (content_rect.x + 14, content_rect.y + 10))
        y = content_rect.y + title.get_height() + 18

        for idx, line in enumerate(section.lines):
            is_highlight = section.highlight_line and line == section.highlight_line
            color = (185, 38, 32) if is_highlight else (74, 58, 43)
            font = self.title_font if is_highlight else self.small_font
            for wrapped in _wrap_text(font, line, content_rect.width - 28):
                if y > content_rect.bottom - font.get_height() - 8:
                    return
                text = font.render(wrapped, True, color)
                panel.blit(text, (content_rect.x + 14, y))
                y += font.get_height() + 3
            y += 6 if is_highlight else 3

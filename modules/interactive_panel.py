from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

from modules.animation import clamp01, ease_out_cubic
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


def _blend_color(start: tuple[int, int, int], end: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp01(t)
    return tuple(int(start[idx] + (end[idx] - start[idx]) * t) for idx in range(3))


@dataclass
class PanelSection:
    title: str
    lines: list[str]


class WoodenButton:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        subtitle: str,
        on_click: Callable[[], None],
        font: pygame.font.Font,
        small_font: pygame.font.Font,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.label = label
        self.subtitle = subtitle
        self.on_click = on_click
        self.font = font
        self.small_font = small_font
        self.hovered = False
        self.hover_amount = 0.0
        self.pressed = 0.0

    def update(self, dt: float) -> None:
        target = 1.0 if self.hovered else 0.0
        self.hover_amount += (target - self.hover_amount) * min(1.0, dt * 12.0)
        self.pressed = max(0.0, self.pressed - dt * 4.5)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.pressed = 1.0
            self.on_click()
            return True
        return False

    def draw(self, surface: pygame.Surface, active: bool = False) -> None:
        hover_t = ease_out_cubic(clamp01(self.hover_amount))
        press_t = clamp01(self.pressed)
        lift = int(4 * hover_t - 2 * press_t)
        draw_rect = self.rect.move(0, -lift)
        shadow_offset = 5 + int(2 * hover_t) + int(2 * press_t)

        fill = _blend_color((148, 104, 56), (180, 126, 71), hover_t if active else hover_t * 0.75)
        edge = _blend_color((90, 56, 24), (124, 80, 41), hover_t if active else hover_t * 0.8)
        highlight = _blend_color((189, 147, 80), (246, 221, 154), hover_t if active else hover_t * 0.75)

        pygame.draw.rect(surface, (58, 38, 20), draw_rect.move(3, shadow_offset), border_radius=12)
        pygame.draw.rect(surface, fill, draw_rect, border_radius=12)
        pygame.draw.rect(surface, highlight, draw_rect.inflate(-10, -10), width=2, border_radius=10)
        pygame.draw.rect(surface, edge, draw_rect, width=2, border_radius=12)

        if active:
            pygame.draw.rect(surface, (250, 221, 147), pygame.Rect(draw_rect.left + 8, draw_rect.top + 8, 6, draw_rect.height - 16), border_radius=6)

        title_color = (255, 247, 228) if active else (250, 239, 214)
        subtitle_color = (240, 220, 179) if active else (224, 205, 168)
        title = self.font.render(self.label, True, title_color)
        surface.blit(title, title.get_rect(midleft=(draw_rect.left + 24, draw_rect.centery - 7)))
        if self.subtitle:
            subtitle = self.small_font.render(self.subtitle, True, subtitle_color)
            surface.blit(subtitle, subtitle.get_rect(midleft=(draw_rect.left + 24, draw_rect.centery + 15)))


class InteractivePanel:
    def __init__(self, season_manager, panel_rect: pygame.Rect, font: pygame.font.Font, *_args, **_kwargs) -> None:
        self.season_manager = season_manager
        self.rect = pygame.Rect(panel_rect)
        self.font = font
        self.title_font = find_chinese_font(24)
        self.small_font = find_chinese_font(18)
        self.micro_font = find_chinese_font(15)
        self.mode = "term"
        self.previous_mode = "term"
        self.transition_progress = 1.0
        self.current_term: dict = {}
        self.buttons: list[WoodenButton] = []
        self._build_buttons()

    def set_term(self, term_data: dict) -> None:
        self.current_term = term_data or {}
        self.mode = "term"
        self.previous_mode = "term"
        self.transition_progress = 1.0

    def _build_buttons(self) -> None:
        left = 16
        top = 16
        width = self.rect.width - 32
        height = 46
        gap = 12
        items = [
            ("认识节气", "看见节令", self._show_term),
            ("我的身体", "感受变化", self._show_body),
            ("我的心情", "照顾情绪", self._show_mood),
        ]
        for idx, (label, subtitle, callback) in enumerate(items):
            btn_rect = pygame.Rect(left, top + idx * (height + gap), width, height)
            self.buttons.append(WoodenButton(btn_rect, label, subtitle, callback, self.font, self.micro_font))

    def _show_term(self) -> None:
        self._switch_mode("term")

    def _show_body(self) -> None:
        self._switch_mode("body")

    def _show_mood(self) -> None:
        self._switch_mode("mood")

    def _switch_mode(self, mode: str) -> None:
        if mode == self.mode:
            return
        self.previous_mode = self.mode
        self.mode = mode
        self.transition_progress = 0.0

    def _season_body_advice(self, season: str) -> str:
        return {
            "spring": "早睡早起，多去户外舒展身体，饮食清淡一些更舒服。",
            "summer": "注意补水，适当午休，出汗后及时擦干，避免着凉。",
            "autumn": "保持作息规律，及时添衣，少吃过冷食物。",
            "winter": "注意保暖，双手双脚别吹冷风，适量活动帮助身体发热。",
        }.get(season, "保持规律作息，跟着季节慢慢调整生活节奏。")

    def _section_for_mode(self, mode: str) -> PanelSection:
        season = self.current_term.get("season") or self.season_manager.get_current_season()
        if mode == "term":
            return PanelSection(
                "认识节气",
                [
                    f"节气名称：{self.current_term.get('name', '')} · {self.current_term.get('title', '')}",
                    f"节气简介：{self.current_term.get('scene', '') or self.current_term.get('description', '')}",
                    f"文化小知识：{self.current_term.get('cultural_knowledge', '节气顺应四时，提醒我们观察自然、照顾身心。')}",
                ],
            )
        if mode == "body":
            return PanelSection(
                "我的身体",
                [
                    f"身体变化：{self.current_term.get('body_change') or self.current_term.get('body', '')}",
                    f"健康建议：{self.current_term.get('health_advice') or self._season_body_advice(season)}",
                    "把作息、饮食和活动节奏放慢一点，身体会更舒服。",
                ],
            )
        return PanelSection(
            "我的心情",
            [
                f"情绪变化：{self.current_term.get('emotion_change') or self.current_term.get('emotion', '')}",
                f"调节方法：{self.current_term.get('emotion_method') or self.current_term.get('method', '')}",
                "跟着节气变化感受情绪，不急着压住它，先慢慢看见它。",
            ],
        )

    def update(self, dt: float) -> None:
        for button in self.buttons:
            button.update(dt)
        if self.transition_progress < 1.0:
            self.transition_progress = min(1.0, self.transition_progress + dt * 3.8)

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

    def draw(self, surface: pygame.Surface, alpha: int = 255) -> None:
        panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        base_rect = panel.get_rect()
        pygame.draw.rect(panel, (34, 24, 16, 210), base_rect, border_radius=18)
        inner_rect = base_rect.inflate(-12, -12)
        pygame.draw.rect(panel, (246, 237, 222, 240), inner_rect, border_radius=14)
        pygame.draw.rect(panel, (127, 96, 64, 150), inner_rect, width=2, border_radius=14)
        pygame.draw.ellipse(panel, (255, 255, 255, 30), pygame.Rect(14, 14, self.rect.width - 80, 120))
        pygame.draw.line(panel, (255, 244, 222, 35), (28, 154), (self.rect.width - 28, 154), 1)

        header_rect = pygame.Rect(18, 10, self.rect.width - 36, 42)
        pygame.draw.rect(panel, (106, 74, 43, 192), header_rect, border_radius=12)
        season = self.current_term.get("season") or self.season_manager.get_current_season()
        season_label = {
            "spring": "春 · 柔和生发",
            "summer": "夏 · 清凉舒展",
            "autumn": "秋 · 收敛沉静",
            "winter": "冬 · 蓄力安定",
        }.get(season, "四季流转")
        title = self.title_font.render(season_label, True, (255, 244, 224))
        panel.blit(title, (header_rect.x + 12, header_rect.y + 8))
        tag = self.micro_font.render("三种视角 · 轻触切换", True, (232, 212, 176))
        panel.blit(tag, (header_rect.right - tag.get_width() - 12, header_rect.y + 13))

        for button in self.buttons:
            button.draw(panel, active=self._button_active_mode(button.label))

        self._draw_section(panel)
        panel.set_alpha(max(0, min(255, alpha)))
        surface.blit(panel, self.rect.topleft)

    def _button_active_mode(self, label: str) -> bool:
        return (label == "认识节气" and self.mode == "term") or (label == "我的身体" and self.mode == "body") or (label == "我的心情" and self.mode == "mood")

    def _draw_section(self, panel: pygame.Surface) -> None:
        content_rect = pygame.Rect(18, 172, self.rect.width - 36, self.rect.height - 186)
        pygame.draw.rect(panel, (250, 246, 236, 228), content_rect, border_radius=12)
        pygame.draw.rect(panel, (160, 130, 94, 156), content_rect, width=1, border_radius=12)

        current_section = self._section_for_mode(self.mode)
        previous_section = self._section_for_mode(self.previous_mode)
        if self.transition_progress < 1.0:
            progress = ease_out_cubic(clamp01(self.transition_progress))
            self._render_section(panel, previous_section, content_rect, int(255 * (1.0 - progress)), int(-10 * progress))
            self._render_section(panel, current_section, content_rect, int(255 * progress), int(12 * (1.0 - progress)))
        else:
            self._render_section(panel, current_section, content_rect, 255, 0)

    def _render_section(self, panel: pygame.Surface, section: PanelSection, content_rect: pygame.Rect, alpha: int, y_offset: int) -> None:
        alpha = max(0, min(255, alpha))
        accent = self._mode_accent(section.title)
        card_rect = content_rect.inflate(-8, -8)
        card_rect.y += y_offset
        card_surf = pygame.Surface(card_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (255, 251, 242, alpha), card_surf.get_rect(), border_radius=10)
        pygame.draw.rect(card_surf, (*accent, alpha), pygame.Rect(0, 0, 8, card_rect.height), border_radius=8)
        pygame.draw.rect(card_surf, (164, 130, 94, int(alpha * 0.6)), card_surf.get_rect(), width=1, border_radius=10)

        badge = self.micro_font.render(section.title, True, accent)
        badge.set_alpha(alpha)
        card_surf.blit(badge, (16, 12))

        y = 42
        line_color = (77, 61, 46)
        for line in section.lines:
            for wrapped in _wrap_text(self.small_font, line, card_rect.width - 34):
                if y > card_rect.height - self.small_font.get_height() - 10:
                    break
                text = self.small_font.render(wrapped, True, line_color)
                text.set_alpha(alpha)
                card_surf.blit(text, (16, y))
                y += self.small_font.get_height() + 4
            y += 4

        panel.blit(card_surf, card_rect.topleft)

    def _mode_accent(self, title: str) -> tuple[int, int, int]:
        return {
            "认识节气": (141, 168, 95),
            "我的身体": (76, 129, 141),
            "我的心情": (172, 98, 102),
        }.get(title, (134, 110, 78))

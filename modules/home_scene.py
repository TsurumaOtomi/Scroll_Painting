"""首页：四季山水长卷。"""

from __future__ import annotations

import math
from typing import Optional

import pygame

from modules.animation import CloudLayer, InkTransition, WaveAnimation
from modules.painter import (
    Hotspot,
    draw_glow_hint,
    draw_grass_cluster,
    draw_lotus,
    draw_mountains,
    draw_moon,
    draw_plum_blossom,
    draw_seal,
    draw_sun,
    draw_tree,
    draw_water,
)
from modules.scene import Scene
from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH
from modules.text import find_chinese_font


class HomeScene(Scene):
    """横向四季长卷，六个节气热点隐藏于自然元素中。"""

    SCROLL_WIDTH = DESIGN_WIDTH * 2.5

    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.scroll_x = 0.0
        self.auto_speed = 15.0
        self.dragging = False
        self.drag_start = 0
        self.scroll_start = 0.0
        self.clouds = CloudLayer(6)
        self.waves = WaveAnimation()
        self.transition = InkTransition()
        self.pending_term: Optional[str] = None
        self.hover_id: Optional[str] = None
        self.pulse = 0.0
        self.seal_font = find_chinese_font(20)
        self.hint_font = find_chinese_font(24)
        self.visited: set[str] = set()
        self._build_hotspots()
        self._prerendered_background: Optional[pygame.Surface] = None
        self._prerender_background()

    def _build_hotspots(self) -> None:
        y_ground = int(DESIGN_HEIGHT * 0.72)
        self.hotspots: list[Hotspot] = [
            Hotspot("lichun", pygame.Rect(280, y_ground - 60, 80, 80), "立春", "grass"),
            Hotspot("chunfen", pygame.Rect(620, y_ground - 150, 100, 100), "春分", "celestial"),
            Hotspot("lixia", pygame.Rect(980, y_ground - 110, 90, 90), "立夏", "tree"),
            Hotspot("xiaoshu", pygame.Rect(1280, y_ground - 70, 80, 80), "小暑", "flower"),
            Hotspot("liqiu", pygame.Rect(1680, y_ground - 90, 90, 90), "立秋", "leaf"),
            Hotspot("dongzhi", pygame.Rect(2100, y_ground - 130, 100, 100), "冬至", "moon"),
        ]

    def _prerender_background(self) -> None:
        paint_h = int(DESIGN_HEIGHT * 0.85)
        self._prerendered_background = pygame.Surface((int(self.SCROLL_WIDTH), paint_h))

        segments = [
            (0, self.SCROLL_WIDTH * 0.25, "spring"),
            (self.SCROLL_WIDTH * 0.25, self.SCROLL_WIDTH * 0.5, "summer"),
            (self.SCROLL_WIDTH * 0.5, self.SCROLL_WIDTH * 0.75, "autumn"),
            (self.SCROLL_WIDTH * 0.75, self.SCROLL_WIDTH, "winter"),
        ]
        for x0, x1, season in segments:
            seg = pygame.Surface((int(x1 - x0), paint_h))
            draw_mountains(seg, season)
            draw_water(seg, int(paint_h * 0.82))
            self._prerendered_background.blit(seg, (int(x0), 0))

    def on_enter(self, **kwargs) -> None:
        self.scroll_x = 0.0
        self.pending_term = None
        self.transition.active = False
        visited = kwargs.get("visited")
        if visited:
            self.visited = set(visited)

    def update(self, dt: float) -> None:
        self.pulse += dt * 3
        if not self.dragging and not self.transition.active:
            self.scroll_x += self.auto_speed * dt
            max_scroll = self.SCROLL_WIDTH - DESIGN_WIDTH
            if self.scroll_x > max_scroll:
                self.scroll_x = 0.0
        self.clouds.update(dt, int(self.SCROLL_WIDTH))
        self.waves.update(dt)
        self.transition.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        paint_h = int(DESIGN_HEIGHT * 0.85)

        # Blit pre-rendered background
        if self._prerendered_background:
            view_rect = pygame.Rect(int(self.scroll_x), 0, DESIGN_WIDTH, paint_h)
            surface.blit(self._prerendered_background, (0, 0), view_rect)

        # Draw dynamic elements onto the main surface
        y_tree = int(paint_h * 0.80)
        seasons_trees = [
            (200, "spring"), (450, "spring"), (750, "summer"), (1050, "summer"),
            (1400, "autumn"), (1750, "autumn"), (2150, "winter"), (2400, "winter"),
        ]
        for tx, ts in seasons_trees:
            draw_tree(surface, int(tx - self.scroll_x), y_tree, 0.7 + (tx % 100) / 200, ts, self.pulse + tx * 0.01)

        draw_grass_cluster(surface, 310 - int(self.scroll_x), y_tree, 1.0, 12)
        draw_sun(surface, 650 - int(self.scroll_x), int(paint_h * 0.25), 40)
        draw_moon(surface, 690 - int(self.scroll_x), int(paint_h * 0.22), 30)
        draw_plum_blossom(surface, 1310 - int(self.scroll_x), y_tree - 20, 1.2)
        draw_lotus(surface, 1320 - int(self.scroll_x), int(paint_h * 0.85))
        draw_moon(surface, 2140 - int(self.scroll_x), int(paint_h * 0.18), 35)

        for hs in self.hotspots:
            # Adjust hotspot position for drawing based on scroll_x
            draw_rect = hs.rect.move(-int(self.scroll_x), 0)
            wx, wy = draw_rect.centerx, draw_rect.centery
            if hs.id in self.visited:
                draw_seal(surface, draw_rect, hs.label, self.seal_font, hover=False)
            elif hs.id == self.hover_id:
                draw_glow_hint(surface, wx, wy, 35, self.pulse)

        self.clouds.draw(surface, int(self.scroll_x))
        self.waves.draw(surface, int(paint_h * 0.82), DESIGN_WIDTH, (255, 255, 255, 60))

        title = self.hint_font.render("四季山水长卷 · 轻触自然中的印记", True, (70, 60, 50))
        title.set_alpha(140)
        surface.blit(title, (DESIGN_WIDTH // 2 - title.get_width() // 2, 20))

        if len(self.visited) >= 6:
            end_hint = self.hint_font.render("已览六节气 · 点击右上角印章进入结语", True, (100, 70, 50))
            end_hint.set_alpha(160)
            surface.blit(end_hint, (DESIGN_WIDTH - end_hint.get_width() - 40, 20))

        if len(self.visited) >= 6:
            end_seal_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)
            draw_seal(surface, end_seal_rect, "终", self.seal_font, self.hover_id == "ending")

        self.transition.draw(surface)

    def _world_pos(self, logical_pos: tuple[int, int]) -> tuple[int, int]:
        return int(logical_pos[0] + self.scroll_x), logical_pos[1]

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if self.transition.active:
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            scaling = self.manager.app.scaling
            logical = scaling.screen_to_logical(pos)

            if len(self.visited) >= 6:
                end_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)
                if end_rect.collidepoint(logical):
                    return "ending"

            wx, wy = self._world_pos(logical)
            for hs in self.hotspots:
                if hs.rect.collidepoint(wx, wy):
                    self.pending_term = hs.id
                    self.transition.start_out(on_complete=self._go_term)
                    return None

            self.dragging = True
            self.drag_start = logical[0]
            self.scroll_start = self.scroll_x

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        elif event.type == pygame.MOUSEMOTION:
            pos = event.pos
            scaling = self.manager.app.scaling
            logical = scaling.screen_to_logical(pos)
            if self.dragging:
                dx = self.drag_start - logical[0]
                self.scroll_x = max(0, min(self.SCROLL_WIDTH - DESIGN_WIDTH, self.scroll_start + dx))
            else:
                wx, wy = self._world_pos(logical)
                self.hover_id = None
                for hs in self.hotspots:
                    if hs.rect.collidepoint(wx, wy):
                        self.hover_id = hs.id
                        break
                if len(self.visited) >= 6:
                    end_rect = pygame.Rect(DESIGN_WIDTH - 90, 20, 56, 56)
                    if end_rect.collidepoint(logical):
                        self.hover_id = "ending"

        return None

    def _go_term(self) -> None:
        if self.pending_term:
            term_id = self.pending_term
            self.pending_term = None
            self.manager.switch("term", term_id=term_id)
            self.manager.apply_pending()
            term_scene = self.manager.current
            if term_scene:
                term_scene.transition.start_in()

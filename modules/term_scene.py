"""节气绘本页。"""

from __future__ import annotations

from typing import Any, Optional

import pygame

from modules.animation import CloudLayer, InkTransition, ParticleSystem, WaveAnimation
from modules.interactive_panel import InteractivePanel
from modules.painter import draw_grass_cluster, draw_moon, draw_mountains, draw_return_hint, draw_sun, draw_tree, draw_water
from modules.scene import Scene
from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH
from modules.season_manager import SeasonManager
from modules.text import ScrollTextRenderer, find_chinese_font


def _season_color(value: str | None, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    if not value:
        return fallback
    value = value.lstrip("#")
    if len(value) != 6:
        return fallback
    try:
        return tuple(int(value[idx : idx + 2], 16) for idx in (0, 2, 4))
    except ValueError:
        return fallback


class TermScene(Scene):
    """单个节气的动态国画页。"""

    def __init__(self, manager, season_manager: SeasonManager, music_manager) -> None:
        super().__init__(manager)
        self.season_manager = season_manager
        self.music_manager = music_manager

        self.text = ScrollTextRenderer()
        self.return_font = find_chinese_font(28)
        self.header_font = find_chinese_font(30)
        self.particles = ParticleSystem(180)
        self.clouds = CloudLayer(4)
        self.waves = WaveAnimation()
        self.transition = InkTransition()
        self.subtitle_font = find_chinese_font(22)
        self.painting_rect = pygame.Rect(40, 36, DESIGN_WIDTH - 80, int(DESIGN_HEIGHT * 0.74))
        panel_rect = pygame.Rect(0, 0, 390, 292)
        panel_rect.x = DESIGN_WIDTH - panel_rect.width - 34
        panel_rect.y = self.painting_rect.bottom - panel_rect.height - 18
        self.interactive_panel = InteractivePanel(season_manager, panel_rect, self.subtitle_font)

        self.term_data: dict[str, Any] = {}
        self.current_season = "spring"
        self.scene_time = 0.0
        self.spawn_clock = 0.0
        self.hover_return = False
        self._return_rect = pygame.Rect(30, 30, 70, 70)

    def on_enter(self, **kwargs) -> None:
        term_id = kwargs.get("term_id", "lichun")
        self.term_data = self.season_manager.get_solar_term_info(term_id) or self.season_manager.get_current_solar_term()
        self.current_season = self.term_data.get("season") or self.season_manager.get_current_season()
        self.interactive_panel.set_term(self.term_data)
        self.text.set_content(
            f"{self.term_data.get('name', '')} · {self.term_data.get('title', '')}",
            self.term_data.get("body", ""),
            self.term_data.get("emotion", ""),
            self.term_data.get("method", ""),
        )
        self.scene_time = 0.0
        self.spawn_clock = 0.0
        self.particles.particles.clear()
        self.transition.active = False
        self.transition.progress = 0.0
        self.transition.start_in()
        self.hover_return = False
        self.music_manager.play_seasonal_music(self.current_season)

    def on_exit(self) -> None:
        self.text.active = False

    def update(self, dt: float) -> None:
        self.scene_time += dt
        self.spawn_clock += dt
        self.text.update(dt)
        self.clouds.update(dt, 1920)
        self.waves.update(dt)
        self.transition.update(dt)
        self._spawn_season_particles()
        self.particles.update(dt, self.text.paint_rect.size)
        self.interactive_panel.update(dt)
        self.music_manager.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        season = self.current_season
        palette = self.season_manager.get_season_data(season).get("colors", {}) if season else {}
        main_color = _season_color(palette.get("main"), (168, 216, 185))
        accent_color = _season_color(palette.get("accent"), (255, 250, 205))
        tertiary_color = _season_color(palette.get("tertiary"), (164, 190, 188))

        draw_mountains(surface, season)
        tint = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        tint.fill((*main_color, 24))
        surface.blit(tint, (0, 0))

        water_color = {
            "spring": (128, 170, 156),
            "summer": (92, 154, 176),
            "autumn": (186, 146, 92),
            "winter": (160, 184, 196),
        }.get(season, (120, 150, 160))
        draw_water(surface, int(self.painting_rect.height * 0.78), color=water_color)

        self._draw_scene_trees(surface)

        if season in ("spring", "summer"):
            draw_sun(surface, 220, 160, 52, 0.95)
        else:
            draw_moon(surface, 236, 158, 42)

        draw_grass_cluster(surface, self.painting_rect.left + 120, self.painting_rect.bottom - 18, 1.0, 12)
        draw_grass_cluster(surface, self.painting_rect.left + 310, self.painting_rect.bottom - 10, 0.9, 10)
        draw_grass_cluster(surface, self.painting_rect.right - 180, self.painting_rect.bottom - 14, 1.0, 9)

        cloud_layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self.clouds.draw(cloud_layer)
        surface.blit(cloud_layer, (0, 0))

        self.particles.draw(surface)
        self.waves.draw(surface, int(self.painting_rect.height * 0.82), self.painting_rect.width, (*tertiary_color, 55))

        title = self.header_font.render(self.term_data.get("name", ""), True, (74, 54, 38))
        subtitle = self.subtitle_font.render(self.term_data.get("title", ""), True, (110, 86, 60))
        surface.blit(title, (58, 40))
        surface.blit(subtitle, (58, 76))

        panel_alpha = 255
        if self.transition.active:
            progress = max(0.0, min(1.0, self.transition.progress))
            if self.transition.mode == "out":
                panel_alpha = int(255 * (1.0 - progress))
            else:
                panel_alpha = int(255 * progress)

        self._return_rect = draw_return_hint(surface, self.return_font, self.hover_return)
        self.text.draw(surface)
        self.interactive_panel.draw(surface, alpha=panel_alpha)
        self.transition.draw(surface)

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if self.transition.active:
            return None

        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            logical_pos = self.manager.app.scaling.screen_to_logical(event.pos)
            logical_event = pygame.event.Event(event.type, {**event.dict, "pos": logical_pos})
        else:
            logical_event = event

        if self.interactive_panel.handle_event(logical_event):
            return None

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._return_home()
            return None
        if event.type == pygame.MOUSEMOTION:
            self.hover_return = self._return_rect.collidepoint(logical_event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._return_rect.collidepoint(logical_event.pos):
                self._return_home()
        return None

    def _draw_scene_trees(self, surface: pygame.Surface) -> None:
        base_y = self.painting_rect.bottom - 20
        draw_tree(surface, self.painting_rect.left + 190, base_y, 0.82, self.current_season, self.scene_time * 0.9)
        draw_tree(surface, self.painting_rect.left + int(self.painting_rect.width * 0.56), base_y + 6, 1.18, self.current_season, self.scene_time * 1.2 + 0.6)
        draw_tree(surface, self.painting_rect.right - 220, base_y - 4, 0.9, self.current_season, self.scene_time * 0.8 + 1.3)

    def _spawn_season_particles(self) -> None:
        if self.spawn_clock < 0.22:
            return
        self.spawn_clock = 0.0
        anchor_x = self.painting_rect.left + int(self.painting_rect.width * 0.56)
        anchor_y = self.painting_rect.bottom - 160
        if self.current_season == "spring":
            self.particles.emit(anchor_x - 18, anchor_y, 4, (189, 224, 155), speed_range=(0.2, 1.0), size_range=(2.5, 5.0), shape="circle", alpha=200)
        elif self.current_season == "summer":
            self.particles.emit(anchor_x - 10, anchor_y + 16, 3, (158, 212, 224), speed_range=(0.2, 1.0), size_range=(2.5, 4.5), shape="circle", alpha=160)
        elif self.current_season == "autumn":
            self.particles.emit(anchor_x, anchor_y + 8, 4, (226, 179, 76), speed_range=(0.5, 1.5), size_range=(5.0, 10.0), shape="leaf", alpha=190)
        else:
            self.particles.emit(anchor_x - 6, anchor_y - 20, 5, (246, 248, 252), speed_range=(0.2, 1.0), size_range=(2.0, 4.5), shape="snow", alpha=230)

    def _return_home(self) -> None:
        term_id = self.term_data.get("id", "")
        if term_id and hasattr(self.manager.app, "mark_visited"):
            self.manager.app.mark_visited(term_id)
        self.text.active = False
        self.transition.start_out(on_complete=self._do_return)

    def _do_return(self) -> None:
        visited = list(getattr(self.manager.app, "visited_terms", []))
        self.manager.switch("home", visited=visited)
        self.manager.apply_pending()
        home_scene = self.manager.current
        if home_scene and hasattr(home_scene, "transition"):
            home_scene.transition.start_in()

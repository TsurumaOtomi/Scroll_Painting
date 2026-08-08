"""程序化国风绘画层。"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from modules.scaling import DESIGN_HEIGHT, DESIGN_WIDTH


# ── 国风配色 ──
PALETTE = {
    "sky_spring": [(180, 210, 230), (200, 225, 240), (220, 235, 245)],
    "sky_summer": [(140, 190, 220), (160, 205, 230), (180, 220, 240)],
    "sky_autumn": [(210, 180, 150), (220, 195, 165), (230, 210, 180)],
    "sky_winter": [(170, 185, 200), (185, 195, 210), (200, 210, 220)],
    "mountain_far": (120, 140, 130),
    "mountain_mid": (90, 110, 95),
    "mountain_near": (60, 80, 65),
    "water": (70, 110, 120),
    "grass": (80, 140, 70),
    "grass_light": (110, 170, 85),
    "trunk": (80, 55, 35),
    "leaf_spring": (90, 160, 75),
    "leaf_summer": (50, 130, 60),
    "leaf_autumn": (200, 120, 40),
    "sun": (255, 220, 140),
    "moon": (230, 235, 245),
    "snow": (240, 245, 250),
    "ink": (35, 30, 28),
    "seal_red": (180, 50, 45),
}


def draw_gradient_sky(surface: pygame.Surface, colors: list[tuple], height: int | None = None) -> None:
    h = height or surface.get_height()
    w = surface.get_width()
    for y in range(h):
        t = y / h
        if t < 0.5:
            c0, c1 = colors[0], colors[1]
            ratio = t * 2
        else:
            c0, c1 = colors[1], colors[2]
            ratio = (t - 0.5) * 2
        r = int(c0[0] + (c1[0] - c0[0]) * ratio)
        g = int(c0[1] + (c1[1] - c0[1]) * ratio)
        b = int(c0[2] + (c1[2] - c0[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (w, y))


def draw_mountain_layer(
    surface: pygame.Surface,
    base_y: int,
    amplitude: float,
    color: tuple,
    seed: int,
    width: int | None = None,
) -> None:
    w = width or surface.get_width()
    rng = random.Random(seed)
    points = [(0, base_y)]
    x = 0
    while x < w:
        x += rng.randint(60, 120)
        points.append((x, base_y - rng.randint(int(amplitude * 0.3), int(amplitude))))
    points.append((w, base_y))
    points.append((w, base_y + 200))
    points.append((0, base_y + 200))
    pygame.draw.polygon(surface, color, points)


def draw_mountains(surface: pygame.Surface, season: str = "spring") -> None:
    w, h = surface.get_size()
    sky_map = {
        "spring": [(232, 244, 220), (215, 236, 185), (248, 240, 182)],
        "summer": [(176, 217, 242), (149, 201, 233), (120, 176, 214)],
        "autumn": [(246, 224, 168), (239, 194, 106), (214, 164, 82)],
        "winter": [(218, 228, 238), (233, 239, 244), (247, 244, 236)],
    }
    mountain_map = {
        "spring": [(176, 203, 167), (138, 176, 132), (104, 139, 106)],
        "summer": [(86, 126, 86), (68, 102, 72), (48, 77, 58)],
        "autumn": [(208, 173, 115), (170, 126, 77), (131, 92, 54)],
        "winter": [(160, 180, 196), (130, 153, 175), (96, 115, 136)],
    }
    draw_gradient_sky(surface, sky_map.get(season, sky_map["spring"]))
    mountains = mountain_map.get(season, mountain_map["spring"])
    draw_mountain_layer(surface, int(h * 0.55), 120, mountains[0], 1, w)
    draw_mountain_layer(surface, int(h * 0.62), 90, mountains[1], 2, w)
    draw_mountain_layer(surface, int(h * 0.70), 60, mountains[2], 3, w)


def draw_water(surface: pygame.Surface, y: int, width: int | None = None, color: tuple[int, int, int] | None = None) -> None:
    w = width or surface.get_width()
    water_rect = pygame.Rect(0, y, w, surface.get_height() - y)
    for i in range(water_rect.height):
        t = i / max(water_rect.height, 1)
        c = color or PALETTE["water"]
        shade = (
            int(c[0] + t * 15),
            int(c[1] + t * 10),
            int(c[2] + t * 8),
        )
        pygame.draw.line(surface, shade, (0, y + i), (w, y + i))


def draw_tree(
    surface: pygame.Surface,
    x: int,
    y: int,
    scale: float = 1.0,
    season: str = "spring",
    sway: float = 0.0,
) -> None:
    def draw_fan_leaf(cx: float, cy: float, size: float, angle: float, color: tuple[int, int, int]) -> None:
        leaf = pygame.Surface((int(size * 4), int(size * 4)), pygame.SRCALPHA)
        center = (int(size * 2), int(size * 2))
        points = [
            center,
            (center[0] + int(size * 1.4), center[1] - int(size * 1.6)),
            (center[0] + int(size * 1.8), center[1] - int(size * 0.2)),
            (center[0] + int(size * 1.6), center[1] + int(size * 1.4)),
            (center[0], center[1] + int(size * 2.0)),
            (center[0] - int(size * 1.6), center[1] + int(size * 1.4)),
            (center[0] - int(size * 1.8), center[1] - int(size * 0.2)),
            (center[0] - int(size * 1.4), center[1] - int(size * 1.6)),
        ]
        pygame.draw.polygon(leaf, color, points)
        pygame.draw.line(leaf, (120, 90, 35), (center[0], center[1] + int(size * 1.6)), (center[0], center[1] - int(size * 1.8)), 2)
        rotated = pygame.transform.rotate(leaf, angle)
        surface.blit(rotated, rotated.get_rect(center=(int(cx), int(cy))))

    def draw_blossom(cx: float, cy: float, size: float, color: tuple[int, int, int]) -> None:
        for idx in range(5):
            angle = idx * (2 * math.pi / 5)
            px = cx + math.cos(angle) * size * 0.85
            py = cy + math.sin(angle) * size * 0.85
            pygame.draw.circle(surface, color, (int(px), int(py)), max(1, int(size * 0.35)))
        pygame.draw.circle(surface, (250, 228, 146), (int(cx), int(cy)), max(1, int(size * 0.25)))

    trunk_h = int(84 * scale)
    trunk_w = max(4, int(12 * scale))
    offset = int(math.sin(sway) * 8 * scale)
    trunk_x = x + offset
    trunk_top = y - trunk_h

    pygame.draw.rect(surface, PALETTE["trunk"], (trunk_x - trunk_w // 2, trunk_top, trunk_w, trunk_h), border_radius=2)

    if season == "spring":
        branch_color = (92, 76, 54)
        leaf_color = (163, 214, 142)
        bud_color = (242, 232, 160)
        for idx, branch_dir in enumerate((-1, -1, 1, 1, 0)):
            branch_y = trunk_top + int(trunk_h * (0.18 + idx * 0.14))
            branch_x = trunk_x + branch_dir * int(18 * scale)
            branch_end_x = branch_x + branch_dir * int(42 * scale)
            branch_end_y = branch_y - int(18 * scale) - idx * 2
            pygame.draw.line(surface, branch_color, (branch_x, branch_y), (branch_end_x, branch_end_y), max(1, int(3 * scale)))
            for twig in range(3):
                twig_x = int(branch_end_x + branch_dir * (8 + twig * 5) * scale)
                twig_y = int(branch_end_y + twig * 8 * scale)
                pygame.draw.line(surface, branch_color, (branch_end_x, branch_end_y), (twig_x, twig_y), max(1, int(2 * scale)))
                pygame.draw.circle(surface, bud_color, (twig_x, twig_y), max(1, int(3 * scale)))
                pygame.draw.circle(surface, leaf_color, (twig_x + int(4 * scale * math.cos(sway + twig)), twig_y + int(3 * scale)), max(1, int(4 * scale)))
        crown = [
            (trunk_x - int(10 * scale), trunk_top + int(10 * scale)),
            (trunk_x - int(36 * scale), trunk_top - int(8 * scale)),
            (trunk_x - int(54 * scale), trunk_top - int(34 * scale)),
            (trunk_x - int(12 * scale), trunk_top - int(22 * scale)),
            (trunk_x + int(8 * scale), trunk_top - int(32 * scale)),
            (trunk_x + int(28 * scale), trunk_top - int(18 * scale)),
            (trunk_x + int(46 * scale), trunk_top - int(6 * scale)),
        ]
        pygame.draw.lines(surface, branch_color, False, crown, max(1, int(2 * scale)))
        for idx in range(8):
            angle = sway * 0.6 + idx * 0.9
            px = trunk_x + math.sin(angle) * 34 * scale
            py = trunk_top - 18 * scale + math.cos(angle * 1.3) * 18 * scale
            pygame.draw.circle(surface, leaf_color, (int(px), int(py)), max(2, int(6 * scale)))

    elif season == "summer":
        branch_color = (82, 66, 44)
        leaf_color = (74, 146, 82)
        leaf_light = (108, 176, 108)
        for idx in range(4):
            branch_y = trunk_top + int(trunk_h * (0.20 + idx * 0.14))
            branch_dir = -1 if idx % 2 == 0 else 1
            branch_x = trunk_x + branch_dir * int(16 * scale)
            branch_end_x = branch_x + branch_dir * int(54 * scale)
            branch_end_y = branch_y - int(24 * scale)
            pygame.draw.line(surface, branch_color, (branch_x, branch_y), (branch_end_x, branch_end_y), max(1, int(4 * scale)))
            for blob in range(4):
                cx = branch_end_x + branch_dir * int((blob - 1.5) * 16 * scale)
                cy = branch_end_y - int((blob % 2) * 8 * scale) + int(math.sin(sway + blob) * 5 * scale)
                radius = int(16 * scale + blob * 3 * scale)
                pygame.draw.circle(surface, leaf_color if blob % 2 == 0 else leaf_light, (cx, cy), radius)
                pygame.draw.circle(surface, (40, 108, 52), (cx, cy), max(1, int(radius * 0.18)), 1)
        for idx in range(8):
            angle = sway + idx * 0.8
            px = trunk_x + math.cos(angle) * 34 * scale
            py = trunk_top - 28 * scale + math.sin(angle * 1.2) * 24 * scale
            draw_fan_leaf(px, py, max(8, 12 * scale), angle * 18, (84, 160, 88))

    elif season == "autumn":
        branch_color = (92, 64, 42)
        leaf_color = (222, 180, 62)
        leaf_deep = (198, 132, 45)
        for idx in range(5):
            branch_y = trunk_top + int(trunk_h * (0.14 + idx * 0.12))
            branch_dir = -1 if idx % 2 == 0 else 1
            branch_x = trunk_x + branch_dir * int(14 * scale)
            branch_end_x = branch_x + branch_dir * int(48 * scale)
            branch_end_y = branch_y - int(16 * scale) - idx * 2
            pygame.draw.line(surface, branch_color, (branch_x, branch_y), (branch_end_x, branch_end_y), max(1, int(3 * scale)))
            for leaf_idx in range(4):
                phase = sway * 0.7 + leaf_idx * 0.8 + idx * 0.35
                lx = branch_end_x + branch_dir * int((leaf_idx - 1.5) * 10 * scale) + int(math.sin(phase) * 8 * scale)
                ly = branch_end_y + int(math.cos(phase * 1.4) * 6 * scale) + leaf_idx * int(2 * scale)
                draw_fan_leaf(lx, ly, max(7, 10 * scale), phase * 24, leaf_color if leaf_idx % 2 == 0 else leaf_deep)
        for drift in range(6):
            fall_phase = sway * 0.9 + drift * 0.7
            lx = trunk_x + math.sin(fall_phase) * 26 * scale + math.cos(fall_phase * 0.5) * 16 * scale
            ly = trunk_top + 22 * scale + drift * 8 * scale + abs(math.sin(fall_phase * 1.3)) * 18 * scale
            draw_fan_leaf(lx, ly, max(6, 9 * scale), fall_phase * 22, leaf_deep if drift % 2 else leaf_color)

    else:
        branch_color = (106, 88, 68)
        blossom_color = (232, 217, 162)
        snow_color = (244, 248, 252)
        for idx in range(5):
            branch_y = trunk_top + int(trunk_h * (0.16 + idx * 0.12))
            branch_dir = -1 if idx % 2 == 0 else 1
            branch_x = trunk_x + branch_dir * int(12 * scale)
            branch_end_x = branch_x + branch_dir * int(44 * scale)
            branch_end_y = branch_y - int(12 * scale) - idx * 2
            pygame.draw.line(surface, branch_color, (branch_x, branch_y), (branch_end_x, branch_end_y), max(1, int(2 * scale)))
            for blossom_idx in range(3):
                bx = branch_end_x + branch_dir * int(blossom_idx * 8 * scale) + int(math.sin(sway + blossom_idx) * 3 * scale)
                by = branch_end_y - int(blossom_idx * 2 * scale)
                draw_blossom(bx, by, max(3, 5 * scale), blossom_color)
        for drift in range(10):
            snow_phase = sway * 0.6 + drift * 0.7
            sx = trunk_x + math.sin(snow_phase) * 40 * scale + math.cos(snow_phase * 0.9) * 18 * scale
            sy = trunk_top - 36 * scale + drift * 10 * scale + abs(math.sin(snow_phase * 1.6)) * 24 * scale
            pygame.draw.circle(surface, snow_color, (int(sx), int(sy)), max(1, int(2 * scale)))


def draw_grass_blade(surface: pygame.Surface, x: int, y: int, height: float, growth: float = 1.0) -> None:
    h = height * growth
    if h < 1:
        return
    color = PALETTE["grass"] if growth < 0.7 else PALETTE["grass_light"]
    pts = [(x, y), (x - 3, y - h * 0.5), (x + 1, y - h)]
    pygame.draw.lines(surface, color, False, pts, 2)


def draw_grass_cluster(surface: pygame.Surface, x: int, y: int, growth: float, count: int = 8) -> None:
    rng = random.Random(x * 7 + y)
    for i in range(count):
        gx = x + rng.randint(-25, 25)
        gh = rng.uniform(15, 35)
        draw_grass_blade(surface, gx, y, gh, growth)


def draw_sun(surface: pygame.Surface, x: int, y: int, radius: int = 50, glow: float = 1.0) -> None:
    for r in range(radius + 30, radius, -3):
        alpha = int(30 * glow * (1 - (r - radius) / 30))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*PALETTE["sun"], alpha), (r, r), r)
        surface.blit(s, (x - r, y - r))
    pygame.draw.circle(surface, PALETTE["sun"], (x, y), radius)


def draw_moon(surface: pygame.Surface, x: int, y: int, radius: int = 40) -> None:
    for r in range(radius + 20, radius, -2):
        alpha = int(20 * (1 - (r - radius) / 20))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*PALETTE["moon"], alpha), (r, r), r)
        surface.blit(s, (x - r, y - r))
    pygame.draw.circle(surface, PALETTE["moon"], (x, y), radius)


def draw_seal(surface: pygame.Surface, target_rect: pygame.Rect, text: str, font: pygame.font.Font, hover: bool = False) -> pygame.Rect:
    color = (200, 60, 50) if hover else PALETTE["seal_red"]
    pygame.draw.rect(surface, color, target_rect, border_radius=4)
    inner = target_rect.inflate(-6, -6)
    pygame.draw.rect(surface, (220, 80, 70) if hover else (190, 45, 40), inner, 1, border_radius=3)
    try:
        rendered = font.render(text, True, (255, 230, 210))
    except Exception:
        rendered = font.render("印", True, (255, 230, 210))
    # Scale font if text is too large for the rect
    while rendered.get_width() > target_rect.width - 10 or rendered.get_height() > target_rect.height - 10:
        font_size = font.get_height() - 1 # get_height() returns the pixel height of the font
        if font_size <= 5: # Minimum font size to prevent infinite loop
            break
        font = pygame.font.Font(font.name, font_size) # Recreate font with smaller size
        rendered = font.render(text, True, (255, 230, 210))
    
    r = rendered.get_rect(center=target_rect.center)
    surface.blit(rendered, r)
    return target_rect


def draw_plum_blossom(surface: pygame.Surface, x: int, y: int, size: float = 1.0) -> None:
    color = (240, 160, 180)
    for i in range(5):
        angle = i * (2 * math.pi / 5) - math.pi / 2
        px = x + math.cos(angle) * 8 * size
        py = y + math.sin(angle) * 8 * size
        pygame.draw.circle(surface, color, (int(px), int(py)), int(5 * size))
    pygame.draw.circle(surface, (255, 220, 100), (x, y), int(3 * size))


def draw_lotus(surface: pygame.Surface, x: int, y: int) -> None:
    for i in range(6):
        angle = i * (math.pi / 3)
        pts = [
            (x, y),
            (x + math.cos(angle - 0.3) * 20, y + math.sin(angle - 0.3) * 12),
            (x + math.cos(angle) * 28, y + math.sin(angle) * 15),
        ]
        pygame.draw.polygon(surface, (255, 190, 200), [(int(p[0]), int(p[1])) for p in pts])
    pygame.draw.circle(surface, (255, 230, 120), (x, y), 6)


@dataclass
class Hotspot:
    id: str
    rect: pygame.Rect
    label: str
    hint_shape: str = "circle"
    style: str = "tree"
    clickable: bool = True
    season: str = "spring"
    tree_x: int = 0
    tree_scale: float = 0.85


def draw_ink_border(surface: pygame.Surface, alpha: int = 40) -> None:
    w, h = surface.get_size()
    border = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(border, (*PALETTE["ink"], alpha), border.get_rect(), 8)
    surface.blit(border, (0, 0))


def draw_return_hint(surface: pygame.Surface, font: pygame.font.Font, hover: bool = False) -> pygame.Rect:
    rect = pygame.Rect(30, 30, 70, 70)
    alpha = 180 if hover else 100
    s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.circle(s, (255, 250, 240, alpha), (35, 35), 32)
    pygame.draw.circle(s, (100, 80, 60, alpha), (35, 35), 32, 2)
    text = font.render("返", True, (80, 60, 45))
    text.set_alpha(alpha + 40)
    s.blit(text, text.get_rect(center=(35, 35)))
    surface.blit(s, rect.topleft)
    return rect


def draw_glow_hint(surface: pygame.Surface, x: int, y: int, radius: int = 30, pulse: float = 0.0) -> None:
    r = radius + int(math.sin(pulse) * 5)
    s = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
    for i in range(3):
        alpha = 40 - i * 10
        pygame.draw.circle(s, (255, 240, 200, alpha), (r + 5, r + 5), r - i * 5)
    surface.blit(s, (x - r - 5, y - r - 5))


def draw_lantern(
    surface: pygame.Surface,
    target_rect: pygame.Rect,
    text: str,
    font: pygame.font.Font,
    hover: bool = False,
    visited: bool = False,
) -> pygame.Rect:
    """红色节日风灯笼按钮，用于清明、冬至等特殊节气。"""
    cx, cy = target_rect.center
    w, h = target_rect.width, target_rect.height
    body_color = (210, 45, 38) if hover else (185, 38, 32)
    if visited:
        body_color = (160, 50, 45)
    rim_color = (240, 190, 80)
    tassel_color = (220, 60, 50)

    body_rect = pygame.Rect(cx - w // 2, cy - h // 2 + 4, w, h - 10)
    pygame.draw.ellipse(surface, body_color, body_rect)
    pygame.draw.ellipse(surface, rim_color, body_rect, 2)
    cap_rect = pygame.Rect(cx - w // 4, body_rect.top - 6, w // 2, 10)
    pygame.draw.rect(surface, rim_color, cap_rect, border_radius=3)
    pygame.draw.line(surface, rim_color, (cx, cap_rect.top - 4), (cx, cap_rect.top - 12), 2)
    pygame.draw.line(surface, tassel_color, (cx - 4, body_rect.bottom), (cx - 6, body_rect.bottom + 14), 2)
    pygame.draw.line(surface, tassel_color, (cx, body_rect.bottom), (cx, body_rect.bottom + 18), 2)
    pygame.draw.line(surface, tassel_color, (cx + 4, body_rect.bottom), (cx + 6, body_rect.bottom + 14), 2)

    text_color = (255, 245, 220)
    rendered = font.render(text, True, text_color)
    while rendered.get_width() > w - 12 or rendered.get_height() > h - 20:
        new_size = max(5, font.get_height() - 1)
        if new_size == font.get_height():
            break
        font = pygame.font.Font(font.name, new_size)
        rendered = font.render(text, True, text_color)
    surface.blit(rendered, rendered.get_rect(center=(cx, cy + 2)))
    return target_rect


def draw_season_label(
    surface: pygame.Surface,
    center_x: int,
    center_y: int,
    text: str,
    font: pygame.font.Font,
) -> None:
    """国风艺术字季节水印，低透明度融入背景。"""
    shadow = font.render(text, True, (90, 110, 80))
    shadow.set_alpha(28)
    main = font.render(text, True, (120, 100, 70))
    main.set_alpha(52)
    shadow_rect = shadow.get_rect(center=(center_x + 2, center_y + 2))
    main_rect = main.get_rect(center=(center_x, center_y))
    surface.blit(shadow, shadow_rect)
    surface.blit(main, main_rect)

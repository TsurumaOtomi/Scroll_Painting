"""动画系统：缓动、粒子、水墨转场。"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, Optional

import pygame


def ease_out_cubic(t: float) -> float:
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_sine(t: float) -> float:
    return -(math.cos(math.pi * t) - 1) / 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def clamp01(t: float) -> float:
    return max(0.0, min(1.0, t))


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    size: float
    color: tuple[int, int, int, int]
    life: float = 1.0
    max_life: float = 1.0
    rotation: float = 0.0
    rot_speed: float = 0.0
    shape: str = "circle"


class ParticleSystem:
    """通用粒子系统：花瓣、雪花、落叶。"""

    def __init__(self, max_particles: int = 200) -> None:
        self.particles: list[Particle] = []
        self.max_particles = max_particles

    def emit(
        self,
        x: float,
        y: float,
        count: int,
        color: tuple[int, int, int],
        speed_range: tuple[float, float] = (0.5, 2.0),
        size_range: tuple[float, float] = (3.0, 8.0),
        shape: str = "circle",
        alpha: int = 180,
    ) -> None:
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break
            angle = random.uniform(-math.pi, math.pi)
            speed = random.uniform(*speed_range)
            size = random.uniform(*size_range)
            life = random.uniform(2.0, 5.0)
            self.particles.append(
                Particle(
                    x=x + random.uniform(-20, 20),
                    y=y + random.uniform(-10, 10),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed + random.uniform(0.3, 1.5),
                    size=size,
                    color=(*color, alpha),
                    life=life,
                    max_life=life,
                    rotation=random.uniform(0, 360),
                    rot_speed=random.uniform(-60, 60),
                    shape=shape,
                )
            )

    def spawn_snow(self, width: int, height: int, count: int = 3) -> None:
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break
            x = random.uniform(0, width)
            life = random.uniform(4.0, 8.0)
            self.particles.append(
                Particle(
                    x=x,
                    y=random.uniform(-20, 0),
                    vx=random.uniform(-0.3, 0.3),
                    vy=random.uniform(0.8, 2.0),
                    size=random.uniform(2, 5),
                    color=(240, 245, 255, 200),
                    life=life,
                    max_life=life,
                    shape="snow",
                )
            )

    def spawn_petals(self, width: int, count: int = 2) -> None:
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break
            x = random.uniform(width * 0.2, width * 0.8)
            life = random.uniform(3.0, 6.0)
            hue = random.choice([(255, 180, 200), (255, 200, 210), (255, 220, 230)])
            self.particles.append(
                Particle(
                    x=x,
                    y=random.uniform(-10, 50),
                    vx=random.uniform(-0.5, 0.5),
                    vy=random.uniform(0.5, 1.5),
                    size=random.uniform(4, 9),
                    color=(*hue, 170),
                    life=life,
                    max_life=life,
                    rotation=random.uniform(0, 360),
                    rot_speed=random.uniform(-90, 90),
                    shape="petal",
                )
            )

    def spawn_autumn_leaves(self, width: int, count: int = 2) -> None:
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break
            x = random.uniform(width * 0.1, width * 0.9)
            life = random.uniform(3.0, 7.0)
            hue = random.choice([(210, 130, 50), (180, 90, 40), (220, 160, 60)])
            self.particles.append(
                Particle(
                    x=x,
                    y=random.uniform(-10, 80),
                    vx=random.uniform(-0.8, 0.8),
                    vy=random.uniform(0.6, 1.8),
                    size=random.uniform(5, 12),
                    color=(*hue, 190),
                    life=life,
                    max_life=life,
                    rotation=random.uniform(0, 360),
                    rot_speed=random.uniform(-120, 120),
                    shape="leaf",
                )
            )

    def update(self, dt: float, bounds: tuple[int, int]) -> None:
        w, h = bounds
        alive: list[Particle] = []
        for p in self.particles:
            p.x += p.vx * dt * 60
            p.y += p.vy * dt * 60
            p.rotation += p.rot_speed * dt
            p.life -= dt
            if p.shape == "petal" or p.shape == "leaf":
                p.vx += math.sin(p.y * 0.02) * 0.02
            if p.life > 0 and -30 < p.y < h + 30:
                alive.append(p)
        self.particles = alive

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            alpha_ratio = clamp01(p.life / p.max_life)
            color = (
                p.color[0],
                p.color[1],
                p.color[2],
                int(p.color[3] * alpha_ratio),
            )
            if p.shape == "circle" or p.shape == "snow":
                s = pygame.Surface((int(p.size * 2), int(p.size * 2)), pygame.SRCALPHA)
                pygame.draw.circle(s, color, (int(p.size), int(p.size)), int(p.size))
                surface.blit(s, (int(p.x - p.size), int(p.y - p.size)))
            elif p.shape == "petal":
                self._draw_petal(surface, p, color)
            elif p.shape == "leaf":
                self._draw_leaf(surface, p, color)

    @staticmethod
    def _draw_petal(surface: pygame.Surface, p: Particle, color: tuple) -> None:
        s = pygame.Surface((int(p.size * 3), int(p.size * 3)), pygame.SRCALPHA)
        cx, cy = int(p.size * 1.5), int(p.size * 1.5)
        pts = [
            (cx, cy - p.size),
            (cx + p.size * 0.8, cy),
            (cx, cy + p.size * 0.6),
            (cx - p.size * 0.8, cy),
        ]
        pygame.draw.polygon(s, color, pts)
        rotated = pygame.transform.rotate(s, p.rotation)
        rect = rotated.get_rect(center=(int(p.x), int(p.y)))
        surface.blit(rotated, rect)

    @staticmethod
    def _draw_leaf(surface: pygame.Surface, p: Particle, color: tuple) -> None:
        s = pygame.Surface((int(p.size * 3), int(p.size * 2)), pygame.SRCALPHA)
        cx, cy = int(p.size * 1.5), int(p.size)
        pts = [(cx, cy - p.size * 0.3), (cx + p.size, cy), (cx, cy + p.size * 0.5), (cx - p.size * 0.8, cy)]
        pygame.draw.polygon(s, color, pts)
        rotated = pygame.transform.rotate(s, p.rotation)
        rect = rotated.get_rect(center=(int(p.x), int(p.y)))
        surface.blit(rotated, rect)


class InkTransition:
    """水墨晕染转场。"""

    def __init__(self) -> None:
        self.active = False
        self.progress = 0.0
        self.duration = 0.8
        self.mode = "out"
        self._on_complete: Optional[Callable[[], None]] = None

    def start_out(self, on_complete: Optional[Callable[[], None]] = None) -> None:
        self.active = True
        self.progress = 0.0
        self.mode = "out"
        self._on_complete = on_complete

    def start_in(self) -> None:
        self.active = True
        self.progress = 0.0
        self.mode = "in"

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.progress += dt / self.duration
        if self.progress >= 1.0:
            self.progress = 1.0
            if self.mode == "out" and self._on_complete:
                self._on_complete()
                self._on_complete = None
                self.mode = "in"
                self.progress = 0.0
            elif self.mode == "in":
                self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return
        w, h = surface.get_size()
        t = ease_in_out_sine(clamp01(self.progress))
        alpha = int(255 * t) if self.mode == "out" else int(255 * (1 - t))
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(8):
            cx = w * (0.2 + i * 0.1) + math.sin(t * math.pi * 2 + i) * 40
            cy = h * 0.5 + math.cos(t * math.pi + i * 0.5) * 60
            radius = int(lerp(50, max(w, h), t) + i * 30)
            ink_color = (20, 18, 16, max(0, alpha - i * 20))
            pygame.draw.circle(overlay, ink_color, (int(cx), int(cy)), radius)
        surface.blit(overlay, (0, 0))


class GrowthAnimation:
    """草木生长动画。"""

    def __init__(self) -> None:
        self.progress = 0.0
        self.speed = 0.15

    def update(self, dt: float) -> None:
        if self.progress < 1.0:
            self.progress = min(1.0, self.progress + dt * self.speed)

    def reset(self) -> None:
        self.progress = 0.0

    @property
    def amount(self) -> float:
        return ease_out_cubic(self.progress)


class CelestialAnimation:
    """日月平衡旋转。"""

    def __init__(self) -> None:
        self.angle = 0.0

    def update(self, dt: float) -> None:
        self.angle += dt * 0.3


class CloudLayer:
    """云雾缓慢移动。"""

    def __init__(self, count: int = 5) -> None:
        self.clouds = [
            {"x": random.uniform(0, 1920), "y": random.uniform(80, 300), "speed": random.uniform(8, 20), "scale": random.uniform(0.6, 1.4)}
            for _ in range(count)
        ]

    def update(self, dt: float, width: int) -> None:
        for c in self.clouds:
            c["x"] += c["speed"] * dt
            if c["x"] > width + 200:
                c["x"] = -200

    def draw(self, surface: pygame.Surface, offset_x: int = 0) -> None:
        for c in self.clouds:
            self._draw_cloud(surface, int(c["x"]) - offset_x, int(c["y"]), c["scale"])

    @staticmethod
    def _draw_cloud(surface: pygame.Surface, x: int, y: int, scale: float) -> None:
        s = pygame.Surface((200, 80), pygame.SRCALPHA)
        color = (255, 255, 255, 35)
        for dx, dy, r in [(40, 40, 30), (80, 35, 35), (120, 42, 28), (160, 38, 32)]:
            pygame.draw.circle(s, color, (int(dx * scale), int(dy * scale)), int(r * scale))
        surface.blit(s, (x, y))


class WaveAnimation:
    """水波流动。"""

    def __init__(self) -> None:
        self.phase = 0.0

    def update(self, dt: float) -> None:
        self.phase += dt * 2.0

    def draw(self, surface: pygame.Surface, y_base: int, width: int, color: tuple) -> None:
        points = []
        for x in range(0, width + 10, 10):
            y = y_base + math.sin(x * 0.008 + self.phase) * 6 + math.sin(x * 0.015 + self.phase * 1.3) * 3
            points.append((x, y))
        if len(points) <= 1:
            return
        if len(color) == 4:
            layer = pygame.Surface((width, 20), pygame.SRCALPHA)
            pygame.draw.lines(layer, color, False, [(p[0], p[1] - y_base + 10) for p in points], 2)
            surface.blit(layer, (0, y_base - 10))
        else:
            pygame.draw.lines(surface, color, False, points, 2)

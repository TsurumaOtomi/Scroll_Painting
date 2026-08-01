"""场景基类与场景管理器。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional

import pygame


class Scene(ABC):
    """所有页面的抽象基类。"""

    def __init__(self, manager: "SceneManager") -> None:
        self.manager = manager

    def on_enter(self, **kwargs: Any) -> None:
        pass

    def on_exit(self) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        return None


class SceneManager:
    """注册并切换场景。"""

    def __init__(self) -> None:
        self.app: Any | None = None
        self._scenes: dict[str, Scene] = {}
        self.current_name: Optional[str] = None
        self.current: Optional[Scene] = None
        self._pending_switch: Optional[tuple[str, dict]] = None

    def register(self, name: str, scene: Scene) -> None:
        self._scenes[name] = scene

    def switch(self, name: str, **kwargs: Any) -> None:
        self._pending_switch = (name, kwargs)

    def apply_pending(self) -> None:
        if not self._pending_switch:
            return
        name, kwargs = self._pending_switch
        self._pending_switch = None
        if self.current:
            self.current.on_exit()
        self.current_name = name
        self.current = self._scenes[name]
        self.current.on_enter(**kwargs)

    def update(self, dt: float) -> None:
        if self.current:
            self.current.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self.current:
            self.current.draw(surface)

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if self.current:
            return self.current.handle_event(event)
        return None

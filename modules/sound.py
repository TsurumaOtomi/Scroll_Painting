"""背景音乐管理。"""

from __future__ import annotations

import os
from typing import Optional

import pygame


class SoundManager:
    """中国风背景音乐，按季节切换。"""

    SEASON_FILES = {
        "spring": "spring_wind.wav",
        "summer": "summer_insects.wav",
        "autumn": "autumn_leaves.wav",
        "winter": "winter_snow.wav",
        "default": "ambient.wav",
    }

    def __init__(self, assets_dir: str) -> None:
        self.assets_dir = assets_dir
        self.music_dir = os.path.join(assets_dir, "music")
        self.enabled = True
        self.volume = 0.35
        self._current_season: Optional[str] = None
        self._initialized = False

    def init(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            self._initialized = True
            self.play_season("default")
        except pygame.error:
            self.enabled = False

    def _music_path(self, filename: str) -> str:
        return os.path.join(self.music_dir, filename)

    def play_season(self, season: str) -> None:
        if not self.enabled or not self._initialized:
            return
        if season == self._current_season:
            return
        filename = self.SEASON_FILES.get(season, self.SEASON_FILES["default"])
        path = self._music_path(filename)
        if not os.path.isfile(path):
            path = self._music_path(self.SEASON_FILES["default"])
        if not os.path.isfile(path):
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play(-1)
            self._current_season = season
        except pygame.error:
            pass

    def set_volume(self, vol: float) -> None:
        self.volume = max(0.0, min(1.0, vol))
        if self._initialized:
            pygame.mixer.music.set_volume(self.volume)

    def stop(self) -> None:
        if self._initialized:
            pygame.mixer.music.stop()

    def pause(self) -> None:
        if self._initialized:
            pygame.mixer.music.pause()

    def unpause(self) -> None:
        if self._initialized:
            pygame.mixer.music.unpause()

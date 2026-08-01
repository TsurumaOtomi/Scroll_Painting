from __future__ import annotations

import json
import os
import random
from dataclasses import dataclass

import pygame


@dataclass
class PendingTransition:
    season: str
    file: str


class MusicManager:
    def __init__(self, music_data_path: str) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            self.enabled = True
        except pygame.error:
            self.enabled = False
        self.music_data = self._load_json(music_data_path)
        self.current_season: str | None = None
        self.current_track: dict | None = None
        self.target_volume = 0.3
        self.fade_duration = 1.2
        self._pending: PendingTransition | None = None
        self._fade_timer = 0.0
        self._fade_state = "idle"

    def _load_json(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _tracks_for_season(self, season_name: str) -> list[dict]:
        for entry in self.music_data:
            if entry.get("season") == season_name:
                return list(entry.get("music", []))
        return []

    def _start_track(self, track: dict, season_name: str, fade_ms: int = 0) -> None:
        music_file = track.get("file", "")
        if not os.path.isabs(music_file):
            music_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), music_file)
        if not os.path.exists(music_file):
            return
        try:
            pygame.mixer.music.load(music_file)
            volume = track.get("volume", self.target_volume)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(-1, fade_ms=fade_ms)
            self.current_season = season_name
            self.current_track = track
        except pygame.error:
            self.enabled = False

    def play_season(self, season_name: str) -> None:
        self.play_seasonal_music(season_name)

    def play_seasonal_music(self, season_name: str) -> None:
        if not self.enabled:
            return
        if self.current_season == season_name and pygame.mixer.music.get_busy():
            return
        tracks = self._tracks_for_season(season_name)
        if not tracks:
            return
        track = random.choice(tracks)
        if self.current_season and self.current_season != season_name and pygame.mixer.music.get_busy():
            pygame.mixer.music.fadeout(int(self.fade_duration * 1000))
            self._pending = PendingTransition(season_name, track.get("file", ""))
            self.current_track = track
            self._fade_state = "waiting"
            self._fade_timer = self.fade_duration
            return
        self._start_track(track, season_name, fade_ms=int(self.fade_duration * 1000))

    def set_volume(self, volume: float) -> None:
        self.target_volume = max(0.0, min(1.0, volume))
        if self.enabled:
            pygame.mixer.music.set_volume(self.target_volume)

    def stop_music(self) -> None:
        if self.enabled:
            pygame.mixer.music.stop()

    def stop(self) -> None:
        self.stop_music()

    def update(self, dt: float = 0.0) -> None:
        if not self.enabled:
            return
        if self._fade_state == "waiting" and self._pending:
            self._fade_timer -= dt
            if self._fade_timer <= 0:
                pending_tracks = self._tracks_for_season(self._pending.season)
                track = None
                for candidate in pending_tracks:
                    if candidate.get("file") == self._pending.file:
                        track = candidate
                        break
                if track is None and pending_tracks:
                    track = pending_tracks[0]
                if track:
                    self._start_track(track, self._pending.season, fade_ms=int(self.fade_duration * 1000))
                self._pending = None
                self._fade_state = "idle"
        elif self.current_season and not pygame.mixer.music.get_busy():
            self.play_seasonal_music(self.current_season)


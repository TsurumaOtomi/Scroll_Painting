"""生成中国风五声音阶 ambient 背景音乐 WAV 文件。"""

from __future__ import annotations

import math
import os
import struct
import wave


SAMPLE_RATE = 44100


def generate_tone(
    frequency: float,
    duration: float,
    volume: float = 0.15,
    fade: float = 0.3,
) -> list[float]:
    samples = int(SAMPLE_RATE * duration)
    result = []
    for i in range(samples):
        t = i / SAMPLE_RATE
        env = 1.0
        if t < fade:
            env = t / fade
        elif t > duration - fade:
            env = (duration - t) / fade
        val = math.sin(2 * math.pi * frequency * t) * volume * env
        val += math.sin(2 * math.pi * frequency * 2 * t) * volume * 0.15 * env
        val += math.sin(2 * math.pi * frequency * 0.5 * t) * volume * 0.2 * env
        result.append(val)
    return result


def mix_tracks(tracks: list[list[float]]) -> list[float]:
    length = max(len(t) for t in tracks)
    mixed = [0.0] * length
    for track in tracks:
        for i, s in enumerate(track):
            mixed[i] += s
    peak = max(abs(s) for s in mixed) if mixed else 1.0
    if peak > 0.95:
        mixed = [s / peak * 0.9 for s in mixed]
    return mixed


def save_wav(path: str, samples: list[float]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples)
        wf.writeframes(frames)


def build_ambient(notes: list[float], total_duration: float = 48.0) -> list[float]:
    """循环播放五声音阶，生成温柔氛围。"""
    track: list[float] = []
    note_duration = 4.0
    idx = 0
    while len(track) / SAMPLE_RATE < total_duration:
        freq = notes[idx % len(notes)]
        track.extend(generate_tone(freq, note_duration, volume=0.08, fade=1.0))
        idx += 1
    target_len = int(SAMPLE_RATE * total_duration)
    return track[:target_len]


PENTATONIC = {
    "spring": [261.63, 293.66, 329.63, 392.00, 440.00],
    "summer": [293.66, 329.63, 369.99, 440.00, 493.88],
    "autumn": [246.94, 277.18, 311.13, 369.99, 415.30],
    "winter": [220.00, 246.94, 277.18, 329.63, 369.99],
    "default": [261.63, 293.66, 329.63, 392.00, 440.00],
}

FILES = {
    "spring_wind.wav": "spring",
    "summer_insects.wav": "summer",
    "autumn_leaves.wav": "autumn",
    "winter_snow.wav": "winter",
    "ambient.wav": "default",
}


def main() -> None:
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "music")
    for filename, key in FILES.items():
        path = os.path.join(base, filename)
        samples = build_ambient(PENTATONIC[key])
        save_wav(path, samples)
        print(f"Generated: {path}")


if __name__ == "__main__":
    main()

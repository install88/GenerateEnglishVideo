from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Speaker:
    speaker_id: str
    display_name: str
    voice_hint: str


@dataclass
class DialogueLine:
    speaker_id: str
    text: str
    emotion: str


@dataclass
class SubtitleLine:
    speaker_id: str
    text: str
    start_seconds: float
    end_seconds: float


@dataclass
class EpisodeScript:
    episode_id: str
    topic: str
    learning_focus: str
    speakers: list[Speaker]
    dialogue_lines: list[DialogueLine]
    subtitle_lines: list[SubtitleLine] = field(default_factory=list)
    youtube_title: str = ""
    youtube_description: str = ""
    youtube_tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class EpisodeAssets:
    episode_dir: Path
    script_path: Path
    manifest_path: Path
    background_path: Path
    subtitles_path: Path
    mixed_audio_path: Path
    video_path: Path
    speaker_audio_paths: dict[str, list[Path]]
    short_script_path: Path | None = None
    short_subtitles_path: Path | None = None
    short_mixed_audio_path: Path | None = None
    short_video_path: Path | None = None


@dataclass
class RenderInputs:
    background_path: Path
    subtitle_lines: list[SubtitleLine]
    mixed_audio_path: Path
    output_path: Path
    width: int
    height: int
    fps: int
    background_mode: str = "cover"

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class AppConfig:
    root_dir: Path
    output_dir: Path
    ready_output_dir: Path
    config_dir: Path
    width: int = 1280
    height: int = 720
    fps: int = 24
    subtitle_mode: str = "en"
    default_privacy_status: str = "private"
    female_voice: str = "en-US-JennyNeural"
    male_voice: str = "en-US-GuyNeural"
    line_gap_seconds: float = 0.18

    @classmethod
    def load(cls, root_dir: Path | str | None = None) -> "AppConfig":
        actual_root = Path(root_dir) if root_dir else Path.cwd()
        output_dir = actual_root / "outputs"
        ready_output_dir = output_dir / "ready_for_youtube"
        config_dir = actual_root / "config"
        return cls(
            root_dir=actual_root,
            output_dir=output_dir,
            ready_output_dir=ready_output_dir,
            config_dir=config_dir,
            width=int(os.getenv("DAILY_VIDEO_WIDTH", "1280")),
            height=int(os.getenv("DAILY_VIDEO_HEIGHT", "720")),
            fps=int(os.getenv("DAILY_VIDEO_FPS", "24")),
            subtitle_mode=os.getenv("DAILY_VIDEO_SUBTITLE_MODE", "en"),
            default_privacy_status=os.getenv("DAILY_VIDEO_PRIVACY_STATUS", "private"),
            female_voice=os.getenv("DAILY_VIDEO_EDGE_FEMALE_VOICE", "en-US-JennyNeural"),
            male_voice=os.getenv("DAILY_VIDEO_EDGE_MALE_VOICE", "en-US-GuyNeural"),
        )

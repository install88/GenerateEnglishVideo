from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import yaml

from .config import AppConfig
from .image_provider import create_portrait_background, generate_cafe_background
from .models import EpisodeAssets, RenderInputs
from .render import render_video
from .script_generator import build_script, build_short_script
from .topics import pick_topic
from .voice_provider import synthesize_dialogue


def _write_srt(subtitles_path: Path, subtitle_lines) -> None:
    def to_timestamp(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int(round((seconds - int(seconds)) * 1000))
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    chunks = []
    for index, line in enumerate(subtitle_lines, start=1):
        chunks.append(
            "\n".join(
                [
                    str(index),
                    f"{to_timestamp(line.start_seconds)} --> {to_timestamp(line.end_seconds)}",
                    line.text,
                    "",
                ]
            )
        )
    subtitles_path.write_text("\n".join(chunks), encoding="utf-8")


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "episode"


def generate_video(
    topic: str | None = None,
    duration_minutes: float = 5,
    subtitle_mode: str = "en",
    root_dir: Path | str | None = None,
    background_image_path: Path | str | None = None,
) -> EpisodeAssets:
    config = AppConfig.load(root_dir=root_dir)
    picked_topic, focus = pick_topic(topic)
    script = build_script(picked_topic, focus, duration_minutes)
    short_script = build_short_script(picked_topic)

    episode_dir_name = f"{script.episode_id}-{_slugify(script.topic)}"
    episode_dir = config.ready_output_dir / episode_dir_name
    episode_dir.mkdir(parents=True, exist_ok=True)

    background_path = episode_dir / "background.png"
    script_path = episode_dir / "script.json"
    short_script_path = episode_dir / "short_script.json"
    subtitles_path = episode_dir / "subtitles.srt"
    short_subtitles_path = episode_dir / "short_subtitles.srt"
    mixed_audio_path = episode_dir / "dialogue_mix.mp3"
    short_mixed_audio_path = episode_dir / "short_dialogue_mix.mp3"
    video_path = episode_dir / "final_video.mp4"
    short_video_path = episode_dir / "short_video.mp4"
    manifest_path = episode_dir / "episode_manifest.yaml"
    short_background_path = episode_dir / "short_background.png"

    if background_image_path:
        source_path = Path(background_image_path)
        background_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, background_path)
    else:
        generate_cafe_background(script, background_path, config.width, config.height)
    speaker_audio_paths, mixed_audio_path, subtitle_lines = synthesize_dialogue(script, episode_dir, config)
    script.subtitle_lines = subtitle_lines
    short_speaker_audio_paths, short_mixed_audio_path, short_subtitle_lines = synthesize_dialogue(short_script, episode_dir / "short_audio", config)
    short_script.subtitle_lines = short_subtitle_lines

    script_path.write_text(json.dumps(script.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    short_script_path.write_text(json.dumps(short_script.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    _write_srt(subtitles_path, subtitle_lines)
    _write_srt(short_subtitles_path, short_subtitle_lines)

    render_video(
        RenderInputs(
            background_path=background_path,
            subtitle_lines=subtitle_lines,
            mixed_audio_path=mixed_audio_path,
            output_path=video_path,
            width=config.width,
            height=config.height,
            fps=config.fps,
        )
    )
    create_portrait_background(background_path, short_background_path, 1080, 1920)
    render_video(
        RenderInputs(
            background_path=short_background_path,
            subtitle_lines=short_subtitle_lines,
            mixed_audio_path=short_mixed_audio_path,
            output_path=short_video_path,
            width=1080,
            height=1920,
            fps=config.fps,
            background_mode="cover",
        )
    )

    manifest = {
        "episode_id": script.episode_id,
        "status": "ready_for_youtube",
        "topic": script.topic,
        "subtitle_mode": subtitle_mode,
        "script_path": str(script_path),
        "background_path": str(background_path),
        "subtitles_path": str(subtitles_path),
        "mixed_audio_path": str(mixed_audio_path),
        "video_path": str(video_path),
        "speaker_audio_paths": {key: [str(path) for path in value] for key, value in speaker_audio_paths.items()},
        "youtube": {
            "title": script.youtube_title,
            "description": script.youtube_description,
            "tags": script.youtube_tags,
            "privacy_status": config.default_privacy_status,
        },
        "shorts": {
            "script_path": str(short_script_path),
            "subtitles_path": str(short_subtitles_path),
            "mixed_audio_path": str(short_mixed_audio_path),
            "video_path": str(short_video_path),
            "speaker_audio_paths": {key: [str(path) for path in value] for key, value in short_speaker_audio_paths.items()},
            "youtube": {
                "title": short_script.youtube_title,
                "description": short_script.youtube_description,
                "tags": short_script.youtube_tags,
                "privacy_status": config.default_privacy_status,
            },
        },
    }
    manifest_path.write_text(yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False), encoding="utf-8")

    return EpisodeAssets(
        episode_dir=episode_dir,
        script_path=script_path,
        manifest_path=manifest_path,
        background_path=background_path,
        subtitles_path=subtitles_path,
        mixed_audio_path=mixed_audio_path,
        video_path=video_path,
        speaker_audio_paths=speaker_audio_paths,
        short_script_path=short_script_path,
        short_subtitles_path=short_subtitles_path,
        short_mixed_audio_path=short_mixed_audio_path,
        short_video_path=short_video_path,
    )


def regenerate_short_for_episode(
    episode_dir: Path | str,
    topic: str,
    root_dir: Path | str | None = None,
    background_image_path: Path | str | None = None,
) -> EpisodeAssets:
    config = AppConfig.load(root_dir=root_dir)
    episode_path = Path(episode_dir)
    episode_path.mkdir(parents=True, exist_ok=True)

    background_path = episode_path / "background.png"
    short_background_path = episode_path / "short_background.png"
    short_script_path = episode_path / "short_script.json"
    short_subtitles_path = episode_path / "short_subtitles.srt"
    short_mixed_audio_path = episode_path / "short_dialogue_mix.mp3"
    short_video_path = episode_path / "short_video.mp4"
    manifest_path = episode_path / "episode_manifest.yaml"

    if background_image_path:
        source_path = Path(background_image_path)
        shutil.copy2(source_path, background_path)

    short_script = build_short_script(topic)
    short_speaker_audio_paths, short_mixed_audio_path, short_subtitle_lines = synthesize_dialogue(short_script, episode_path / "short_audio", config)
    short_script.subtitle_lines = short_subtitle_lines

    short_script_path.write_text(json.dumps(short_script.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    _write_srt(short_subtitles_path, short_subtitle_lines)
    create_portrait_background(background_path, short_background_path, 1080, 1920)
    render_video(
        RenderInputs(
            background_path=short_background_path,
            subtitle_lines=short_subtitle_lines,
            mixed_audio_path=short_mixed_audio_path,
            output_path=short_video_path,
            width=1080,
            height=1920,
            fps=config.fps,
            background_mode="cover",
        )
    )

    manifest_data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    manifest_data["shorts"] = {
        "script_path": str(short_script_path),
        "subtitles_path": str(short_subtitles_path),
        "mixed_audio_path": str(short_mixed_audio_path),
        "video_path": str(short_video_path),
        "speaker_audio_paths": {key: [str(path) for path in value] for key, value in short_speaker_audio_paths.items()},
        "youtube": {
            "title": short_script.youtube_title,
            "description": short_script.youtube_description,
            "tags": short_script.youtube_tags,
            "privacy_status": config.default_privacy_status,
        },
    }
    manifest_path.write_text(yaml.safe_dump(manifest_data, allow_unicode=True, sort_keys=False), encoding="utf-8")

    return EpisodeAssets(
        episode_dir=episode_path,
        script_path=episode_path / "script.json",
        manifest_path=manifest_path,
        background_path=background_path,
        subtitles_path=episode_path / "subtitles.srt",
        mixed_audio_path=episode_path / "dialogue_mix.mp3",
        video_path=episode_path / "final_video.mp4",
        speaker_audio_paths={},
        short_script_path=short_script_path,
        short_subtitles_path=short_subtitles_path,
        short_mixed_audio_path=short_mixed_audio_path,
        short_video_path=short_video_path,
    )

from __future__ import annotations

import asyncio
from pathlib import Path
import re

import edge_tts
from moviepy import AudioClip, AudioFileClip, concatenate_audioclips
from edge_tts.exceptions import NoAudioReceived

from .config import AppConfig
from .models import DialogueLine, EpisodeScript, SubtitleLine


VOICE_BY_SPEAKER = {
    "female": "female",
    "male": "male",
}


async def _synthesize_line(text: str, voice: str, output_path: Path) -> None:
    normalized_text = re.sub(r"[\"']", "", text).strip()
    candidates = [text, normalized_text] if normalized_text != text else [text]
    last_error: Exception | None = None

    for candidate in candidates:
        for _ in range(3):
            try:
                communicate = edge_tts.Communicate(text=candidate, voice=voice, rate="+0%", volume="+0%")
                await communicate.save(str(output_path))
                return
            except NoAudioReceived as exc:
                last_error = exc
                await asyncio.sleep(0.6)

    if last_error:
        raise last_error


def _build_silence_clip(duration: float) -> AudioClip:
    return AudioClip(lambda t: 0, duration=max(0.0, duration), fps=44100)


def synthesize_dialogue(script: EpisodeScript, episode_dir: Path, config: AppConfig) -> tuple[dict[str, list[Path]], Path, list[SubtitleLine]]:
    audio_dir = episode_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    line_paths: list[Path] = []
    speaker_audio_paths: dict[str, list[Path]] = {"female": [], "male": []}

    async def run() -> None:
        for index, line in enumerate(script.dialogue_lines, start=1):
            filename = f"{index:03d}-{line.speaker_id}.mp3"
            output_path = audio_dir / filename
            voice = config.female_voice if line.speaker_id == "female" else config.male_voice
            await _synthesize_line(line.text, voice, output_path)
            line_paths.append(output_path)
            speaker_audio_paths[line.speaker_id].append(output_path)

    asyncio.run(run())

    timeline: list[SubtitleLine] = []
    clips = []
    current_time = 0.0
    lead_in_seconds = 0.08

    for line, path in zip(script.dialogue_lines, line_paths):
        clip = AudioFileClip(str(path))
        subtitle_start = max(0.0, current_time - lead_in_seconds)
        timeline.append(
            SubtitleLine(
                speaker_id=line.speaker_id,
                text=line.text,
                start_seconds=subtitle_start,
                end_seconds=current_time + clip.duration,
            )
        )
        clips.append(clip)
        if config.line_gap_seconds > 0:
            clips.append(_build_silence_clip(config.line_gap_seconds))
        current_time += clip.duration + config.line_gap_seconds

    composed = concatenate_audioclips(clips)
    mixed_audio_path = episode_dir / "dialogue_mix.mp3"
    composed.write_audiofile(str(mixed_audio_path), fps=44100, logger=None)
    composed.close()
    for clip in clips:
        clip.close()

    return speaker_audio_paths, mixed_audio_path, timeline

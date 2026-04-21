from __future__ import annotations

import os
import textwrap
from pathlib import Path

from moviepy import AudioFileClip, CompositeVideoClip, ImageClip
from PIL import Image, ImageDraw, ImageFont

from .models import RenderInputs, SubtitleLine


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        font_path = Path(candidate)
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def _build_subtitle_card(text: str, width: int, speaker_id: str, output_path: Path) -> Path:
    card_width = int(width * 0.78)
    label_font = _load_font(22)
    font = _load_font(28)
    speaker_label = "Winnie" if speaker_id == "female" else "Aster"
    wrapped = textwrap.fill(text, width=36, break_long_words=False)
    measure = Image.new("RGBA", (card_width, 300), (0, 0, 0, 0))
    measure_draw = ImageDraw.Draw(measure)
    bbox = measure_draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=8)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    card_height = max(126, int(text_height + 78))

    card = Image.new("RGBA", (card_width, card_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    fill = (57, 45, 70, 196) if speaker_id == "female" else (42, 57, 74, 196)
    draw.rounded_rectangle((0, 0, card_width, card_height), radius=24, fill=fill)
    draw.text((28, 18), speaker_label, font=label_font, fill=(247, 203, 171, 255))
    bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=8)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    draw.multiline_text(
        ((card_width - text_width) / 2, 46 + (card_height - 46 - text_height) / 2 - 6),
        wrapped,
        font=font,
        fill=(255, 250, 246, 255),
        align="center",
        spacing=8,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    card.save(output_path)
    return output_path


def render_video(inputs: RenderInputs) -> Path:
    audio = AudioFileClip(str(inputs.mixed_audio_path))
    bg = ImageClip(str(inputs.background_path), duration=audio.duration)
    if inputs.background_mode == "contain":
        bg = bg.resized(height=inputs.height)
        if bg.w > inputs.width:
            bg = bg.resized(width=inputs.width)
    else:
        bg = bg.resized((inputs.width, inputs.height))
    bg = bg.with_audio(audio)

    subtitle_dir = inputs.output_path.parent / "subtitle_cards"
    overlays = []
    for index, subtitle in enumerate(inputs.subtitle_lines, start=1):
        card_path = _build_subtitle_card(
            subtitle.text,
            inputs.width,
            subtitle.speaker_id,
            subtitle_dir / f"{index:03d}.png",
        )
        overlay = (
            ImageClip(str(card_path))
            .with_start(subtitle.start_seconds)
            .with_duration(max(0.1, subtitle.end_seconds - subtitle.start_seconds))
            .with_position(("center", int(inputs.height * 0.74)))
        )
        overlays.append(overlay)

    final = CompositeVideoClip([bg, *overlays], size=(inputs.width, inputs.height))
    temp_audiofile = inputs.output_path.parent / "render_temp_audio.m4a"
    final.write_videofile(
        str(inputs.output_path),
        fps=inputs.fps,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile=str(temp_audiofile),
        remove_temp=False,
        logger=None,
    )
    final.close()
    bg.close()
    audio.close()
    for overlay in overlays:
        overlay.close()
    if temp_audiofile.exists():
        os.remove(temp_audiofile)
    return inputs.output_path

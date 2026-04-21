from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .models import EpisodeScript


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def generate_cafe_background(script: EpisodeScript, output_path: Path, width: int, height: int) -> Path:
    image = Image.new("RGB", (width, height), "#f6eadf")
    draw = ImageDraw.Draw(image)

    for y in range(height):
        ratio = y / max(1, height - 1)
        color = (
            int(255 - ratio * 38),
            int(244 - ratio * 30),
            int(232 - ratio * 18),
        )
        draw.line((0, y, width, y), fill=color)

    wall_left = 70
    wall_top = 70
    wall_right = width - 70
    wall_bottom = height - 120
    draw.rounded_rectangle(
        (wall_left, wall_top, wall_right, wall_bottom),
        radius=42,
        fill="#fff8f2",
        outline="#d8b29a",
        width=4,
    )
    draw.rectangle((0, height - 150, width, height), fill="#caa17b")
    draw.rectangle((0, height - 170, width, height - 150), fill="#b88a62")

    for x in (185, width - 325):
        draw.rounded_rectangle((x, 130, x + 140, 170), radius=18, fill="#f2c58f")
        draw.rounded_rectangle((x + 18, 155, x + 122, 320), radius=16, fill="#ffdca6")
        draw.arc((x + 34, 178, x + 106, 248), 180, 360, fill="#fff5d7", width=5)
        draw.rectangle((x + 64, 215, x + 76, 320), fill="#d79c64")

    shelf_y = 175
    draw.rounded_rectangle((470, shelf_y, 830, shelf_y + 18), radius=8, fill="#9b6d4f")
    for idx, color in enumerate(["#db7b7b", "#7cb4d6", "#f0b35f", "#92c98c", "#c299d6"]):
        left = 500 + idx * 62
        draw.rounded_rectangle((left, shelf_y - 58, left + 36, shelf_y), radius=6, fill=color)
    draw.ellipse((905, 92, 1030, 217), fill="#ffe2a8", outline="#f3c56b", width=4)
    draw.ellipse((935, 122, 1000, 187), fill="#fff7de")

    table_box = (385, 430, 900, 660)
    draw.ellipse(table_box, fill="#cb9360", outline="#9e6b46", width=8)
    draw.ellipse((430, 458, 855, 628), fill="#e3b07a")

    for cup_box in ((545, 485, 620, 560), (670, 500, 745, 575)):
        draw.rounded_rectangle(cup_box, radius=16, fill="#fff8f1", outline="#714e43", width=3)
    draw.arc((620, 500, 652, 542), start=270, end=90, fill="#714e43", width=3)
    draw.arc((745, 516, 777, 558), start=270, end=90, fill="#714e43", width=3)
    draw.arc((555, 458, 595, 508), start=160, end=325, fill="#fff8f1", width=3)
    draw.arc((680, 473, 720, 523), start=160, end=325, fill="#fff8f1", width=3)

    # Left character
    draw.ellipse((245, 245, 415, 435), fill="#64443d")
    draw.rounded_rectangle((280, 405, 430, 650), radius=34, fill="#f59ca0")
    draw.rounded_rectangle((290, 440, 345, 650), radius=24, fill="#ffd8d8")
    draw.rounded_rectangle((365, 440, 420, 650), radius=24, fill="#ffd8d8")
    draw.ellipse((270, 265, 390, 400), fill="#ffd5c2")
    draw.chord((262, 245, 400, 405), start=180, end=360, fill="#6c4940")
    draw.ellipse((305, 315, 317, 327), fill="#5a3c35")
    draw.ellipse((345, 315, 357, 327), fill="#5a3c35")
    draw.arc((318, 340, 348, 360), start=10, end=170, fill="#d07e7e", width=3)
    draw.ellipse((305, 470, 350, 510), fill="#f59ca0")
    draw.ellipse((360, 455, 405, 495), fill="#f59ca0")

    # Right character
    draw.ellipse((860, 245, 1030, 435), fill="#6c564d")
    draw.rounded_rectangle((845, 405, 995, 650), radius=34, fill="#7fb3d0")
    draw.rounded_rectangle((855, 440, 910, 650), radius=24, fill="#d8edf6")
    draw.rounded_rectangle((930, 440, 985, 650), radius=24, fill="#d8edf6")
    draw.ellipse((885, 265, 1005, 400), fill="#f9d8c0")
    draw.chord((880, 245, 1015, 402), start=180, end=360, fill="#745f56")
    draw.ellipse((915, 315, 927, 327), fill="#5a3c35")
    draw.ellipse((955, 315, 967, 327), fill="#5a3c35")
    draw.arc((928, 340, 958, 360), start=10, end=170, fill="#c47f63", width=3)
    draw.ellipse((855, 458, 900, 498), fill="#7fb3d0")
    draw.ellipse((935, 470, 980, 510), fill="#7fb3d0")

    draw.rounded_rectangle((110, 92, width - 110, 168), radius=28, fill=(255, 248, 239), outline="#e0c3b0", width=3)
    for x in range(118, width - 118, 26):
        draw.line((x, 105, x - 40, 160), fill=(255, 238, 226), width=2)

    title_font = _load_font(42)
    subtitle_font = _load_font(26)
    draw.text((145, 105), "Daily English Conversation", font=title_font, fill="#754f44")
    draw.text((145, 146), script.topic.title(), font=subtitle_font, fill="#aa725e")

    image = image.filter(ImageFilter.GaussianBlur(radius=0.2))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path)
    return output_path


def create_portrait_background(source_path: Path, output_path: Path, width: int, height: int) -> Path:
    source = Image.open(source_path).convert("RGB")
    bg = source.resize((width, height), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=16))

    fitted = source.copy()
    fitted.thumbnail((int(width * 0.94), int(height * 0.6)), Image.Resampling.LANCZOS)
    paste_x = (width - fitted.width) // 2
    paste_y = int(height * 0.12)
    bg.paste(fitted, (paste_x, paste_y))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        (paste_x - 18, paste_y - 18, paste_x + fitted.width + 18, paste_y + fitted.height + 18),
        radius=28,
        fill=(255, 255, 255, 48),
    )
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bg.save(output_path)
    return output_path

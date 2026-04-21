from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .pipeline import generate_video, regenerate_short_for_episode
from .youtube import upload_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an English daily dialogue video.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate a full video package.")
    generate_parser.add_argument("--topic", type=str, default=None, help="Optional conversation topic.")
    generate_parser.add_argument("--duration-minutes", type=float, default=5.0, help="Approximate target duration.")
    generate_parser.add_argument("--subtitle-mode", type=str, default="en", help="Subtitle mode.")
    generate_parser.add_argument("--background-image", type=Path, default=None, help="Optional custom background image.")
    generate_parser.add_argument("--root-dir", type=Path, default=Path.cwd(), help="Project root.")

    upload_parser = subparsers.add_parser("upload", help="Upload a generated episode to YouTube.")
    upload_parser.add_argument("manifest", type=Path, help="Path to episode_manifest.yaml")
    upload_parser.add_argument("--privacy-status", type=str, default=None, help="Optional upload privacy override.")
    upload_parser.add_argument("--root-dir", type=Path, default=Path.cwd(), help="Project root.")

    short_parser = subparsers.add_parser("regenerate-short", help="Regenerate only the Shorts package for an existing episode.")
    short_parser.add_argument("episode_dir", type=Path, help="Path to the episode folder")
    short_parser.add_argument("--topic", type=str, required=True, help="Topic for the Shorts script")
    short_parser.add_argument("--background-image", type=Path, default=None, help="Optional custom background image.")
    short_parser.add_argument("--root-dir", type=Path, default=Path.cwd(), help="Project root.")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "generate":
        assets = generate_video(
            topic=args.topic,
            duration_minutes=args.duration_minutes,
            subtitle_mode=args.subtitle_mode,
            root_dir=args.root_dir,
            background_image_path=args.background_image,
        )
        print(f"Episode created: {assets.episode_dir}")
        print(f"Video: {assets.video_path}")
        if assets.short_video_path:
            print(f"Short: {assets.short_video_path}")
        print(f"Manifest: {assets.manifest_path}")
        return

    if args.command == "upload":
        manifest_data = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
        youtube_data = manifest_data["youtube"]
        response = upload_video(
            config_dir=args.root_dir / "config",
            video_path=Path(manifest_data["video_path"]),
            title=youtube_data["title"],
            description=youtube_data["description"],
            tags=youtube_data["tags"],
            privacy_status=args.privacy_status or youtube_data["privacy_status"],
        )
        print(f"Upload complete: {response.get('id')}")
        return

    if args.command == "regenerate-short":
        assets = regenerate_short_for_episode(
            episode_dir=args.episode_dir,
            topic=args.topic,
            root_dir=args.root_dir,
            background_image_path=args.background_image,
        )
        print(f"Short regenerated: {assets.short_video_path}")
        print(f"Manifest: {assets.manifest_path}")
        return

    parser.error("Unknown command")

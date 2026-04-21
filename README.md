# Daily English With Winnie And Aster

Generate English learning videos for the YouTube channel **Daily English with Winnie and Aster**.

This project produces:

- A long-form English conversation video, usually around 10 minutes.
- A companion Shorts video focused on vocabulary learning.
- Structured scripts, subtitles, audio files, YouTube metadata, and upload-ready MP4 files.

## Quick Start

```powershell
python -m pip install -r requirements.txt
python -m daily_english_video generate --topic "planning a spring trip with AI" --background-image "C:\Users\insta\Downloads\scene.png"
```

If no topic is provided, the generator can choose a daily-life English topic automatically.

```powershell
python -m daily_english_video generate
```

## Output Folders

Draft episode assets are written under:

```text
outputs/<episode_id>/
```

Upload-ready packages are written under:

```text
outputs/ready_for_youtube/<episode_id>-<topic-slug>/
```

Each ready folder should contain the files needed for YouTube upload, including:

- `final_video.mp4`
- `short_video.mp4`
- `episode_manifest.yaml`
- `script.json`
- subtitle files
- audio files
- YouTube title and description metadata

## Current Production Notes

- Channel name: `Daily English with Winnie and Aster`
- Main characters: Winnie and Aster
- Long-video opening should be short so subtitles do not overflow.
- Long-video ending should include a simple subscribe call-to-action.
- Shorts should teach vocabulary with an English definition and English example sentence.
- Scene art is generated manually in ChatGPT image generation, then passed into this project with `--background-image`.

## Optional YouTube Upload

The uploader skeleton uses the official YouTube Data API, but manual YouTube Studio upload is currently recommended.

To experiment with API upload later, place your OAuth client secret JSON at:

```text
config/youtube_client_secret.json
```

Then run:

```powershell
python -m daily_english_video upload outputs/<episode_id>/episode_manifest.yaml
```

## Environment Variables

```text
DAILY_VIDEO_WIDTH=1280
DAILY_VIDEO_HEIGHT=720
DAILY_VIDEO_FPS=24
DAILY_VIDEO_PRIVACY_STATUS=private
DAILY_VIDEO_DEFAULT_TOPIC=
DAILY_VIDEO_EDGE_FEMALE_VOICE=en-US-JennyNeural
DAILY_VIDEO_EDGE_MALE_VOICE=en-US-GuyNeural
```

## Documentation

- `VIDEO_PIPELINE.md`: English workflow documentation.
- `VIDEO_PIPELINE.zh-TW.md`: Traditional Chinese workflow documentation.

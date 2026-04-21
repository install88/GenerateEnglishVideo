from daily_english_video.script_generator import build_script


def test_build_script_has_required_fields():
    script = build_script("ordering coffee", "polite requests", 5)
    assert script.topic == "ordering coffee"
    assert len(script.speakers) == 2
    assert len(script.dialogue_lines) > 10
    assert script.youtube_title
    assert script.youtube_description
    assert script.youtube_tags

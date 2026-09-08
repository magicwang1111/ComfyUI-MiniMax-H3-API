import json

import pytest

import minimax_test_nodes as nodes
from test_media_nodes import FakeClient


def content(*roles):
    result = [{"type": "text", "text": "A cat walks."}]
    for role in roles:
        kind = "video_url" if role == "reference_video" else "audio_url" if role == "reference_audio" else "image_url"
        result.append({"type": kind, "role": role, kind: {"url": "mm_file://123"}})
    return result


@pytest.mark.parametrize("cls", [nodes.MiniMaxH3MaxGenerateVideo, nodes.MiniMaxH3MaxTurboGenerateVideo])
@pytest.mark.parametrize("mode", nodes.PROMPT_EXPANSION_MODES)
def test_max_options_and_frame_payload(monkeypatch, cls, mode):
    fake = FakeClient()
    monkeypatch.setattr(nodes, "_client", lambda: fake)
    result = cls().generate(content("first_frame", "last_frame"), "480P", "15", "16:9", mode, 4294967295)
    assert fake.payload["model"] == cls.MODEL
    assert fake.payload["ratio"] == "adaptive"
    assert fake.payload["duration"] == 15
    assert fake.payload["extra"] == {"prompt_expansion_mode": mode}
    assert fake.payload["seed"] == 4294967295
    assert "style" not in fake.payload
    assert json.loads(result["result"][4]) == fake.payload


def test_max_accepts_multimodal_and_legacy_arguments(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(nodes, "_client", lambda: fake)
    media = content("reference_image", "reference_video", "reference_audio")
    nodes.MiniMaxH3MaxGenerateVideo().generate(media, "768P", 5, "adaptive")
    assert fake.payload["content"] == media
    assert fake.payload["extra"] == {"prompt_expansion_mode": "balanced"}
    assert "seed" not in fake.payload


@pytest.mark.parametrize("cls", [nodes.MiniMaxH3MaxGenerateVideo, nodes.MiniMaxH3MaxTurboGenerateVideo])
@pytest.mark.parametrize("roles,message", [
    (("last_frame",), "requires first_frame"),
    (("first_frame", "reference_image"), "cannot be mixed"),
    (("first_frame", "first_frame"), "At most 1"),
])
def test_invalid_frames_never_submit(monkeypatch, cls, roles, message):
    monkeypatch.setattr(nodes, "_client", lambda: pytest.fail("must not submit"))
    with pytest.raises(ValueError, match=message):
        cls().generate(content(*roles), "768P", 5, "adaptive")


@pytest.mark.parametrize("roles,message", [
    (("reference_audio",), "cannot be used alone"),
    (("reference_image",) * 9 + ("reference_video",) * 3 + ("reference_audio",), "At most 12"),
    (("reference_image",) * 10, "At most 9"),
])
def test_max_reference_limits(monkeypatch, roles, message):
    monkeypatch.setattr(nodes, "_client", lambda: pytest.fail("must not submit"))
    with pytest.raises(ValueError, match=message):
        nodes.MiniMaxH3MaxGenerateVideo().generate(content(*roles), "768P", 5, "adaptive")


@pytest.mark.parametrize("kwargs", [{"seed": -1}, {"seed": 4294967296}, {"seed": 1.5},
                                    {"prompt_expansion_mode": "balance"}])
def test_invalid_options_never_submit(monkeypatch, kwargs):
    monkeypatch.setattr(nodes, "_client", lambda: pytest.fail("must not submit"))
    with pytest.raises(ValueError):
        nodes.MiniMaxH3MaxGenerateVideo().generate(content(), "768P", 5, "16:9", **kwargs)


@pytest.mark.parametrize("model,resolution,usage,cn,us", [
    (nodes.MAX_MODEL, "480P", {"output_seconds": 5, "input_seconds": 0, "input_image_count": 2}, "1.650", "0.250"),
    (nodes.MAX_MODEL, "480P", {"output_seconds": 5, "input_seconds": 10, "input_image_count": 0}, "5.350", "0.803"),
    (nodes.MAX_MODEL, "768P", {"total_seconds": 15, "input_seconds": 10, "input_image_count": 3, "input_audio_seconds": 10}, "12.700", "1.904"),
    (nodes.MAX_TURBO_MODEL, "480P", {"output_seconds": 5}, "0.850", "0.125"),
    (nodes.MAX_TURBO_MODEL, "768P", {"total_seconds": 5}, "1.300", "0.200"),
])
def test_documented_prices(model, resolution, usage, cn, us):
    payload = {"task": {"usage": usage}}
    assert f"CNY ¥{cn}" in nodes._generation_cost_summary(payload, model, resolution)
    assert f"USD ${us}" in nodes._generation_cost_summary(payload, model, resolution, "https://api.minimax.io")


def test_max_total_seconds_alone_cannot_determine_cost():
    assert "无法准确估算" in nodes._generation_cost_summary(
        {"task": {"usage": {"total_seconds": 15}}}, nodes.MAX_MODEL, "768P"
    )


def test_turbo_registered_and_has_supported_inputs():
    cls = nodes.NODE_CLASS_MAPPINGS["MiniMax H3 Max Turbo Generate Video"]
    assert cls is nodes.MiniMaxH3MaxTurboGenerateVideo
    inputs = cls.INPUT_TYPES()
    assert inputs["required"]["resolution"][0] == ["480P", "768P"]
    assert inputs["required"]["duration"][0] == [str(i) for i in range(5, 16)]
    assert inputs["optional"]["prompt_expansion_mode"][1]["default"] == "balanced"

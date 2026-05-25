from __future__ import annotations

import json
from PIL import Image

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.platform_package import (
    build_description,
    build_shorts_cut_plan,
    build_tags,
    build_thumbnail_plan,
    build_title_variants,
    export_platform_package,
)
from core.persistence import load_manifest
from core.style_bible import default_style_bible


def _manifest_payload(tmp_path, scene_count: int = 5):
    engine = NarrativeEngine()
    style = default_style_bible()
    run = engine.generate_run("A distribution proof story where POV moves by consequence.", scene_count=scene_count)

    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)

    manifest_path = export_manifest(
        run,
        output_dir=str(tmp_path / "manifests"),
        style_bible=style,
    )
    return manifest_path, load_manifest(manifest_path)


def test_platform_package_creates_distribution_files(tmp_path):
    manifest_path, payload = _manifest_payload(tmp_path)

    package = export_platform_package(
        manifest_path,
        platform="YouTube",
        output_root=tmp_path / "platform_packages",
    )

    expected = {
        "title_variants.md",
        "description.md",
        "tags.json",
        "thumbnail_plan.json",
        "thumbnail_cover.png",
        "shorts_cut_plan.json",
        "publish_checklist.md",
        "platform_package.json",
        "index.md",
    }

    assert package.platform == "youtube"
    assert package.run_id == payload["run"]["id"]
    assert {path.name for path in package.files} == expected

    for path in package.files:
        assert path.exists()
        if path.suffix != ".png":
            assert path.read_text(encoding="utf-8").strip()

    thumbnail_image = Image.open(package.output_dir / "thumbnail_cover.png")
    assert thumbnail_image.size == (1280, 720)


def test_platform_package_builders_use_manifest_context(tmp_path):
    _manifest_path, payload = _manifest_payload(tmp_path, scene_count=4)

    titles = build_title_variants(payload)
    description = build_description(payload)
    tags = build_tags(payload)
    thumbnail = build_thumbnail_plan(payload)
    shorts = build_shorts_cut_plan(payload)

    assert len(titles) == 5
    assert "POV" in titles[2]
    assert "4 scenes" in description
    assert "AI storytelling" in tags
    assert thumbnail["canvas"] == "1280x720"
    assert thumbnail["source_run_id"] == payload["run"]["id"]
    assert len(shorts) == 4


def test_platform_package_summary_json_is_valid(tmp_path):
    manifest_path, payload = _manifest_payload(tmp_path)

    package = export_platform_package(
        manifest_path,
        platform="youtube",
        output_root=tmp_path / "platform_packages",
    )

    summary_path = package.output_dir / "platform_package.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert summary["kind"] == "dynamic_narrative_platform_package"
    assert summary["run_id"] == payload["run"]["id"]
    assert summary["pov_shift_count"] == len(payload["run"]["pov_shifts"])
    assert summary["title_variants"]
    assert summary["tags"]

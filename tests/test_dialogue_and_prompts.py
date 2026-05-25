from __future__ import annotations

import json

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.style_bible import default_style_bible


def test_dialogue_pressure_engine_enriches_every_scene():
    engine = NarrativeEngine()
    run = engine.generate_run("A proof story transfers pressure between people.", scene_count=5)

    enrich_run_dialogue(run, default_style_bible())

    for scene in run.scenes:
        assert len(scene.dialogue) == 3
        assert all(line.text for line in scene.dialogue)
        assert all(line.emotional_subtext for line in scene.dialogue)


def test_shot_prompt_generator_enriches_every_scene_with_style_rules():
    engine = NarrativeEngine()
    run = engine.generate_run("A proof story transfers pressure between people.", scene_count=5)
    style_bible = default_style_bible()

    enrich_run_shot_prompts(run, style_bible)

    for scene in run.scenes:
        assert len(scene.shot_prompts) == 3
        assert all(prompt.prompt for prompt in scene.shot_prompts)
        assert all(prompt.negative_prompt for prompt in scene.shot_prompts)
        assert all(prompt.continuity_notes for prompt in scene.shot_prompts)
        assert style_bible.color_palette[0] in scene.shot_prompts[0].prompt


def test_manifest_exports_style_bible_dialogue_and_shot_prompts(tmp_path):
    engine = NarrativeEngine()
    style_bible = default_style_bible()

    run = engine.generate_run("A proof story exports production assets.", scene_count=5)
    enrich_run_dialogue(run, style_bible)
    enrich_run_shot_prompts(run, style_bible)

    manifest_path = export_manifest(run, output_dir=str(tmp_path), style_bible=style_bible)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert payload["schema_version"] == "1.1"
    assert payload["style_bible"]["title"] == style_bible.title

    scenes = payload["run"]["scenes"]
    assert len(scenes) == 5
    assert all(scene["dialogue"] for scene in scenes)
    assert all(scene["shot_prompts"] for scene in scenes)

from __future__ import annotations

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.persistence import (
    list_manifest_files,
    load_manifest,
    load_run_history,
    record_manifest_run,
    save_run_history,
)
from core.style_bible import default_style_bible


def test_manifest_can_be_loaded_and_validated(tmp_path):
    engine = NarrativeEngine()
    run = engine.generate_run("Persistence proof story.", scene_count=3)
    style = default_style_bible()

    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)

    manifest_path = export_manifest(run, output_dir=str(tmp_path), style_bible=style)
    payload = load_manifest(manifest_path)

    assert payload["kind"] == "dynamic_narrative_story_run"
    assert payload["run"]["id"] == run.id
    assert payload["style_bible"]["title"] == style.title


def test_record_manifest_run_saves_deduped_history(tmp_path):
    engine = NarrativeEngine()
    run = engine.generate_run("History proof story.", scene_count=4)

    manifest_path = export_manifest(run, output_dir=str(tmp_path / "manifests"))
    history_path = tmp_path / "projects" / "run_history.json"

    first_entry = record_manifest_run(manifest_path, history_path=history_path)
    second_entry = record_manifest_run(manifest_path, history_path=history_path)

    history = load_run_history(history_path)

    assert first_entry.run_id == second_entry.run_id
    assert len(history) == 1
    assert history[0].run_id == run.id
    assert history[0].scene_count == 4
    assert history[0].manifest_path == str(manifest_path)


def test_save_run_history_handles_empty_history(tmp_path):
    history_path = tmp_path / "projects" / "run_history.json"

    save_run_history([], history_path=history_path)
    history = load_run_history(history_path)

    assert history == []


def test_list_manifest_files_orders_newest_first(tmp_path):
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"

    first.write_text("{}", encoding="utf-8")
    second.write_text("{}", encoding="utf-8")

    files = list_manifest_files(tmp_path)

    assert files[0].name == "second.json"
    assert files[1].name == "first.json"

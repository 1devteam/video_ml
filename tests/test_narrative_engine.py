from __future__ import annotations

from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.scoring import narrative_weight, select_pov


def test_generate_run_creates_complete_internal_contract(tmp_path):
    engine = NarrativeEngine()

    run = engine.generate_run(
        story_seed="A test event forces perspective to move through consequence.",
        scene_count=5,
    )

    assert run.id.startswith("run_")
    assert run.story_seed
    assert len(run.characters) == 3
    assert len(run.scenes) == 5
    assert len(run.events) == 5
    assert len(run.consequences) == 5
    assert run.current_pov_character_id is not None

    for scene in run.scenes:
        assert scene.id.startswith("scene_")
        assert scene.pov_character_id
        assert scene.summary
        assert scene.objective
        assert scene.emotional_target
        assert scene.dialogue
        assert scene.shot_prompts
        assert scene.consequences_created

    manifest_path = export_manifest(run, output_dir=str(tmp_path))

    assert manifest_path.exists()
    manifest_text = manifest_path.read_text(encoding="utf-8")
    assert '"kind": "dynamic_narrative_story_run"' in manifest_text
    assert run.id in manifest_path.name


def test_pov_scoring_selects_living_character_with_highest_weight():
    engine = NarrativeEngine()
    run = engine.create_run("test seed")

    selected = select_pov(run.characters)
    selected_weight = narrative_weight(selected)

    assert selected.alive
    assert selected_weight == max(narrative_weight(character) for character in run.characters)


def test_story_run_records_narrative_first_pov_shift_reasons():
    engine = NarrativeEngine()

    run = engine.generate_run(
        story_seed="A test event creates enough pressure to justify POV transfer.",
        scene_count=5,
    )

    assert run.pov_shifts

    for shift in run.pov_shifts:
        assert shift.reason
        assert "The story shifts from" in shift.reason
        assert "can no longer carry the active consequence" in shift.reason
        assert "where the story must continue" in shift.reason
        assert shift.new_weight >= shift.previous_weight


def test_no_dead_or_random_pov_selection():
    engine = NarrativeEngine()
    run = engine.create_run("test seed")

    run.characters[0].alive = False

    selected = select_pov(run.characters)

    assert selected.alive
    assert selected.id != run.characters[0].id

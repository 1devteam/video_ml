from __future__ import annotations

from core.project_profile import ensure_default_project_profile
from ui.app import DEFAULT_STORY_SEED, build_ui_state


def test_ui_state_builds_story_run_contract():
    ensure_default_project_profile()
    state = build_ui_state(DEFAULT_STORY_SEED, scene_count=5)

    assert "run" in state
    assert "manifest_path" in state
    assert "pov_summary" in state
    assert "style_bible" in state

    run = state["run"]

    assert len(run.scenes) == 5
    assert run.pov_shifts
    assert state["manifest_path"].endswith(".json")
    assert state["pov_summary"]


def test_ui_state_contains_dialogue_and_shot_prompts():
    state = build_ui_state(DEFAULT_STORY_SEED, scene_count=3)
    run = state["run"]

    assert len(run.scenes) == 3

    for scene in run.scenes:
        assert scene.dialogue
        assert scene.shot_prompts

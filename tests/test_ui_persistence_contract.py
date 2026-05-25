from __future__ import annotations

from core.persistence import load_run_history
from ui.app import DEFAULT_STORY_SEED, build_ui_state


def test_ui_story_generation_records_history():
    state = build_ui_state(DEFAULT_STORY_SEED, scene_count=2)
    run = state["run"]

    history = load_run_history()

    assert any(entry.run_id == run.id for entry in history)

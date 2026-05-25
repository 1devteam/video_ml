from __future__ import annotations

from pathlib import Path


WORKFLOW_PATH = Path(".github/workflows/ci.yml")


def test_ci_workflow_exists():
    assert WORKFLOW_PATH.exists()


def test_ci_workflow_runs_required_quality_commands():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")

    required = [
        'python -m pip install -e ".[dev]"',
        "python -m pytest -q",
        "python -m compileall .",
        "python scripts/quality_gate.py --skip-git-clean-check",
        "git status --short",
    ]

    for command in required:
        assert command in text


def test_ci_workflow_uses_pinned_major_action_versions():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "actions/checkout@v4" in text
    assert "actions/setup-python@v5" in text
    assert 'python-version: "3.12"' in text


def test_ci_workflow_cleans_generated_artifacts_before_clean_check():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "rm -rf data/projects data/style_bibles .pytest_cache video_ml.egg-info exports outputs/demo" in text
    assert 'test -z "$(git status --short)"' in text

from __future__ import annotations

from pathlib import Path

from scripts.quality_gate import (
    GENERATED_PATHS,
    GateResult,
    GateStep,
    cleanup_generated_artifacts,
)


def test_gate_result_passes_only_when_all_steps_pass():
    passing = GateResult(
        steps=[
            GateStep(name="tests", passed=True, detail="ok"),
            GateStep(name="compile", passed=True, detail="ok"),
        ]
    )
    failing = GateResult(
        steps=[
            GateStep(name="tests", passed=True, detail="ok"),
            GateStep(name="compile", passed=False, detail="bad"),
        ]
    )

    assert passing.passed
    assert not failing.passed
    assert passing.summary_lines()[-1] == "RESULT: PASS"
    assert failing.summary_lines()[-1] == "RESULT: FAIL"


def test_cleanup_generated_artifacts_removes_expected_paths(tmp_path, monkeypatch):
    import scripts.quality_gate as quality_gate

    generated = [
        tmp_path / "data" / "projects",
        tmp_path / "data" / "style_bibles",
        tmp_path / ".pytest_cache",
        tmp_path / "video_ml.egg-info",
        tmp_path / "exports",
        tmp_path / "outputs" / "demo",
    ]

    for path in generated:
        path.mkdir(parents=True)
        (path / "artifact.txt").write_text("generated", encoding="utf-8")

    monkeypatch.setattr(quality_gate, "GENERATED_PATHS", generated)

    step = cleanup_generated_artifacts()

    assert step.passed
    assert all(not path.exists() for path in generated)


def test_generated_paths_contract_contains_runtime_artifacts():
    expected = {
        Path("data/projects"),
        Path("data/style_bibles"),
        Path(".pytest_cache"),
        Path("video_ml.egg-info"),
        Path("exports"),
        Path("outputs/demo"),
    }

    assert set(GENERATED_PATHS) == expected

from __future__ import annotations

import json

from scripts.run_demo import run_demo


def test_run_demo_creates_complete_local_artifacts(tmp_path):
    result = run_demo(
        story_seed="A demo command proof story.",
        scene_count=3,
        platform="YouTube",
        output_dir=tmp_path / "demo",
    )

    assert result.manifest_path.exists()
    assert result.proof_package_dir.exists()
    assert result.proof_zip.exists()
    assert result.platform_package_dir.exists()
    assert result.platform_zip.exists()
    assert result.manifest_readiness_percent == 100.0
    assert result.manifest_readiness_grade == "pitch-ready"
    assert result.platform_readiness_percent == 100.0
    assert result.platform_readiness_grade == "pitch-ready"
    assert result.summary_path.exists()

    summary = json.loads(result.summary_path.read_text(encoding="utf-8"))
    assert summary["run_id"] == result.run_id
    assert summary["proof_zip"].endswith(".zip")
    assert summary["platform_zip"].endswith(".zip")

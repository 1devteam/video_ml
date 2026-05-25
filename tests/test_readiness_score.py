from __future__ import annotations

import json

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.platform_package import export_platform_package
from core.readiness_score import (
    score_manifest_payload,
    score_manifest_readiness,
    score_platform_package_readiness,
    write_readiness_report,
)
from core.persistence import load_manifest
from core.style_bible import default_style_bible


def _manifest(tmp_path, scene_count: int = 5):
    engine = NarrativeEngine()
    style = default_style_bible()
    run = engine.generate_run("Readiness proof story.", scene_count=scene_count)
    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)
    manifest_path = export_manifest(run, output_dir=str(tmp_path / "manifests"), style_bible=style)
    return manifest_path, load_manifest(manifest_path)


def test_manifest_readiness_scores_complete_run(tmp_path):
    manifest_path, payload = _manifest(tmp_path)

    report = score_manifest_readiness(manifest_path)

    assert report.run_id == payload["run"]["id"]
    assert report.percent == 100.0
    assert report.grade == "pitch-ready"
    assert all(check.passed for check in report.checks)


def test_manifest_readiness_detects_missing_dialogue(tmp_path):
    _manifest_path, payload = _manifest(tmp_path)
    payload["run"]["scenes"][0]["dialogue"] = []

    report = score_manifest_payload(payload)

    dialogue_check = next(check for check in report.checks if check.name == "dialogue_completeness")

    assert not dialogue_check.passed
    assert report.percent < 100.0


def test_platform_package_readiness_scores_complete_package(tmp_path):
    manifest_path, _payload = _manifest(tmp_path)
    package = export_platform_package(manifest_path, output_root=tmp_path / "platform_packages")

    report = score_platform_package_readiness(package.output_dir, manifest_path=manifest_path)

    assert report.grade == "pitch-ready"
    assert report.percent == 100.0
    assert all(check.passed for check in report.checks)


def test_platform_package_readiness_detects_missing_thumbnail(tmp_path):
    manifest_path, _payload = _manifest(tmp_path)
    package = export_platform_package(manifest_path, output_root=tmp_path / "platform_packages")

    (package.output_dir / "thumbnail_cover.png").unlink()

    report = score_platform_package_readiness(package.output_dir, manifest_path=manifest_path)
    thumbnail_check = next(check for check in report.checks if check.name == "thumbnail_presence")

    assert not thumbnail_check.passed
    assert report.percent < 100.0


def test_write_readiness_report_exports_json(tmp_path):
    manifest_path, _payload = _manifest(tmp_path)
    report = score_manifest_readiness(manifest_path)

    output = write_readiness_report(report, tmp_path / "readiness.json")
    payload = json.loads(output.read_text(encoding="utf-8"))

    assert payload["run_id"] == report.run_id
    assert payload["percent"] == report.percent

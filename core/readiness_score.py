from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.persistence import load_manifest


@dataclass(frozen=True)
class ReadinessCheck:
    name: str
    score: float
    max_score: float
    passed: bool
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "score": self.score,
            "max_score": self.max_score,
            "passed": self.passed,
            "detail": self.detail,
        }


@dataclass(frozen=True)
class ReadinessReport:
    run_id: str
    score: float
    max_score: float
    percent: float
    grade: str
    checks: list[ReadinessCheck]

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "score": self.score,
            "max_score": self.max_score,
            "percent": self.percent,
            "grade": self.grade,
            "checks": [check.to_dict() for check in self.checks],
        }


def score_manifest_readiness(manifest_path: str | Path) -> ReadinessReport:
    payload = load_manifest(manifest_path)
    return score_manifest_payload(payload)


def score_manifest_payload(payload: dict[str, Any]) -> ReadinessReport:
    run = payload["run"]
    checks = [
        _check_scene_completeness(run),
        _check_pov_shift_clarity(run),
        _check_dialogue_completeness(run),
        _check_shot_prompt_completeness(run),
        _check_style_bible_presence(payload),
        _check_consequence_continuity(run),
    ]

    return _build_report(run_id=run["id"], checks=checks)


def score_platform_package_readiness(
    package_dir: str | Path,
    manifest_path: str | Path | None = None,
) -> ReadinessReport:
    path = Path(package_dir)
    if not path.exists():
        raise FileNotFoundError(f"Platform package not found: {path}")

    if manifest_path is not None:
        manifest_report = score_manifest_readiness(manifest_path)
        run_id = manifest_report.run_id
        checks = list(manifest_report.checks)
    else:
        summary = _load_optional_json(path / "platform_package.json")
        run_id = str(summary.get("run_id", path.parent.name))
        checks = []

    checks.extend(
        [
            _check_required_platform_files(path),
            _check_title_variants_file(path),
            _check_thumbnail_presence(path),
            _check_shorts_cut_plan(path),
            _check_publish_checklist(path),
        ]
    )

    return _build_report(run_id=run_id, checks=checks)


def write_readiness_report(
    report: ReadinessReport,
    output_path: str | Path,
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
    return path


def _check_scene_completeness(run: dict[str, Any]) -> ReadinessCheck:
    scenes = run.get("scenes", [])
    complete = bool(scenes) and all(
        scene.get("summary")
        and scene.get("objective")
        and scene.get("emotional_target")
        and scene.get("pov_character_id")
        for scene in scenes
    )

    score = 15.0 if complete else 0.0
    return ReadinessCheck(
        name="scene_completeness",
        score=score,
        max_score=15.0,
        passed=complete,
        detail=f"{len(scenes)} scenes inspected.",
    )


def _check_pov_shift_clarity(run: dict[str, Any]) -> ReadinessCheck:
    shifts = run.get("pov_shifts", [])
    complete = bool(shifts) and all(
        shift.get("reason")
        and "story" in shift.get("reason", "").lower()
        and shift.get("new_weight", 0) >= shift.get("previous_weight", 0)
        for shift in shifts
    )

    score = 15.0 if complete else 0.0
    return ReadinessCheck(
        name="pov_shift_clarity",
        score=score,
        max_score=15.0,
        passed=complete,
        detail=f"{len(shifts)} POV shifts inspected.",
    )


def _check_dialogue_completeness(run: dict[str, Any]) -> ReadinessCheck:
    scenes = run.get("scenes", [])
    complete = bool(scenes) and all(scene.get("dialogue") for scene in scenes)

    score = 12.5 if complete else 0.0
    return ReadinessCheck(
        name="dialogue_completeness",
        score=score,
        max_score=12.5,
        passed=complete,
        detail="Every scene has dialogue." if complete else "One or more scenes are missing dialogue.",
    )


def _check_shot_prompt_completeness(run: dict[str, Any]) -> ReadinessCheck:
    scenes = run.get("scenes", [])
    complete = bool(scenes) and all(scene.get("shot_prompts") for scene in scenes)

    score = 12.5 if complete else 0.0
    return ReadinessCheck(
        name="shot_prompt_completeness",
        score=score,
        max_score=12.5,
        passed=complete,
        detail="Every scene has shot prompts." if complete else "One or more scenes are missing shot prompts.",
    )


def _check_style_bible_presence(payload: dict[str, Any]) -> ReadinessCheck:
    style = payload.get("style_bible", {})
    required = ["title", "tone", "visual_style", "camera_language", "lighting"]
    complete = all(style.get(key) for key in required)

    score = 10.0 if complete else 0.0
    return ReadinessCheck(
        name="style_bible_presence",
        score=score,
        max_score=10.0,
        passed=complete,
        detail="Style bible has core fields." if complete else "Style bible missing core fields.",
    )


def _check_consequence_continuity(run: dict[str, Any]) -> ReadinessCheck:
    consequences = run.get("consequences", [])
    scenes = run.get("scenes", [])
    created_ids = {
        consequence_id
        for scene in scenes
        for consequence_id in scene.get("consequences_created", [])
    }
    consequence_ids = {item.get("id") for item in consequences}

    complete = bool(consequences) and created_ids.issubset(consequence_ids)

    score = 10.0 if complete else 0.0
    return ReadinessCheck(
        name="consequence_continuity",
        score=score,
        max_score=10.0,
        passed=complete,
        detail=f"{len(consequences)} consequences inspected.",
    )


def _check_required_platform_files(path: Path) -> ReadinessCheck:
    required = {
        "title_variants.md",
        "description.md",
        "tags.json",
        "thumbnail_plan.json",
        "shorts_cut_plan.json",
        "publish_checklist.md",
        "platform_package.json",
        "index.md",
    }
    present = {item.name for item in path.iterdir() if item.is_file()}
    missing = sorted(required - present)
    passed = not missing

    return ReadinessCheck(
        name="platform_files",
        score=10.0 if passed else 0.0,
        max_score=10.0,
        passed=passed,
        detail="All required platform files present." if passed else f"Missing: {', '.join(missing)}",
    )


def _check_title_variants_file(path: Path) -> ReadinessCheck:
    title_file = path / "title_variants.md"
    if not title_file.exists():
        return ReadinessCheck(
            name="title_variants",
            score=0.0,
            max_score=5.0,
            passed=False,
            detail="title_variants.md missing.",
        )

    lines = [
        line
        for line in title_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and line.strip()[0].isdigit()
    ]
    passed = len(lines) >= 3

    return ReadinessCheck(
        name="title_variants",
        score=5.0 if passed else 0.0,
        max_score=5.0,
        passed=passed,
        detail=f"{len(lines)} title variants found.",
    )


def _check_thumbnail_presence(path: Path) -> ReadinessCheck:
    thumbnail = path / "thumbnail_cover.png"
    passed = thumbnail.exists() and thumbnail.stat().st_size > 0

    return ReadinessCheck(
        name="thumbnail_presence",
        score=5.0 if passed else 0.0,
        max_score=5.0,
        passed=passed,
        detail="Thumbnail cover present." if passed else "thumbnail_cover.png missing.",
    )


def _check_shorts_cut_plan(path: Path) -> ReadinessCheck:
    payload = _load_optional_json(path / "shorts_cut_plan.json")
    cuts = payload.get("cuts", [])
    passed = bool(cuts)

    return ReadinessCheck(
        name="shorts_cut_plan",
        score=3.0 if passed else 0.0,
        max_score=3.0,
        passed=passed,
        detail=f"{len(cuts)} shorts cuts found.",
    )


def _check_publish_checklist(path: Path) -> ReadinessCheck:
    checklist = path / "publish_checklist.md"
    if not checklist.exists():
        passed = False
        count = 0
    else:
        count = checklist.read_text(encoding="utf-8").count("- [ ]")
        passed = count >= 5

    return ReadinessCheck(
        name="publish_checklist",
        score=3.0 if passed else 0.0,
        max_score=3.0,
        passed=passed,
        detail=f"{count} checklist items found.",
    )


def _build_report(run_id: str, checks: list[ReadinessCheck]) -> ReadinessReport:
    score = round(sum(check.score for check in checks), 3)
    max_score = round(sum(check.max_score for check in checks), 3)
    percent = round((score / max_score) * 100, 2) if max_score else 0.0

    return ReadinessReport(
        run_id=run_id,
        score=score,
        max_score=max_score,
        percent=percent,
        grade=_grade(percent),
        checks=checks,
    )


def _grade(percent: float) -> str:
    if percent >= 95:
        return "pitch-ready"
    if percent >= 80:
        return "needs-review"
    if percent >= 60:
        return "rough-proof"
    return "not-ready"


def _load_optional_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))

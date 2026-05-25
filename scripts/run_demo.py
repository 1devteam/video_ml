from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agents.story import generate_story_run
from core.archive_export import export_directory_zip
from core.platform_package import export_platform_package
from core.proof_package import export_proof_package
from core.readiness_score import (
    score_manifest_readiness,
    score_platform_package_readiness,
    write_readiness_report,
)


DEFAULT_DEMO_SEED = (
    "A courier dies delivering a sealed drive, and the story follows whoever "
    "inherits the strongest consequence."
)


@dataclass(frozen=True)
class DemoRunResult:
    run_id: str
    manifest_path: Path
    proof_package_dir: Path
    proof_zip: Path
    platform_package_dir: Path
    platform_zip: Path
    manifest_readiness_percent: float
    manifest_readiness_grade: str
    platform_readiness_percent: float
    platform_readiness_grade: str
    summary_path: Path

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "manifest_path": str(self.manifest_path),
            "proof_package_dir": str(self.proof_package_dir),
            "proof_zip": str(self.proof_zip),
            "platform_package_dir": str(self.platform_package_dir),
            "platform_zip": str(self.platform_zip),
            "manifest_readiness_percent": self.manifest_readiness_percent,
            "manifest_readiness_grade": self.manifest_readiness_grade,
            "platform_readiness_percent": self.platform_readiness_percent,
            "platform_readiness_grade": self.platform_readiness_grade,
            "summary_path": str(self.summary_path),
        }


def run_demo(
    story_seed: str = DEFAULT_DEMO_SEED,
    scene_count: int = 5,
    platform: str = "YouTube",
    output_dir: str | Path = "outputs/demo",
) -> DemoRunResult:
    run, manifest_path = generate_story_run(story_seed=story_seed, scene_count=scene_count)

    proof_package = export_proof_package(manifest_path)
    proof_archive = export_directory_zip(proof_package.output_dir)

    platform_package = export_platform_package(manifest_path, platform=platform)
    platform_archive = export_directory_zip(platform_package.output_dir)

    manifest_report = score_manifest_readiness(manifest_path)
    platform_report = score_platform_package_readiness(
        platform_package.output_dir,
        manifest_path=manifest_path,
    )

    demo_dir = Path(output_dir)
    demo_dir.mkdir(parents=True, exist_ok=True)

    manifest_readiness_path = demo_dir / f"{run.id}_manifest_readiness.json"
    platform_readiness_path = demo_dir / f"{run.id}_platform_readiness.json"
    write_readiness_report(manifest_report, manifest_readiness_path)
    write_readiness_report(platform_report, platform_readiness_path)

    result = DemoRunResult(
        run_id=run.id,
        manifest_path=Path(manifest_path),
        proof_package_dir=proof_package.output_dir,
        proof_zip=proof_archive.archive_path,
        platform_package_dir=platform_package.output_dir,
        platform_zip=platform_archive.archive_path,
        manifest_readiness_percent=manifest_report.percent,
        manifest_readiness_grade=manifest_report.grade,
        platform_readiness_percent=platform_report.percent,
        platform_readiness_grade=platform_report.grade,
        summary_path=demo_dir / f"{run.id}_demo_summary.json",
    )

    result.summary_path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the full VIDEO_ML local demo pipeline.")
    parser.add_argument("--story-seed", default=DEFAULT_DEMO_SEED)
    parser.add_argument("--scene-count", type=int, default=5)
    parser.add_argument("--platform", default="YouTube")
    parser.add_argument("--output-dir", default="outputs/demo")
    args = parser.parse_args()

    result = run_demo(
        story_seed=args.story_seed,
        scene_count=args.scene_count,
        platform=args.platform,
        output_dir=args.output_dir,
    )

    print("VIDEO_ML demo complete")
    print(f"run_id: {result.run_id}")
    print(f"manifest: {result.manifest_path}")
    print(f"proof_package: {result.proof_package_dir}")
    print(f"proof_zip: {result.proof_zip}")
    print(f"platform_package: {result.platform_package_dir}")
    print(f"platform_zip: {result.platform_zip}")
    print(
        "manifest_readiness: "
        f"{result.manifest_readiness_percent:.2f}% {result.manifest_readiness_grade}"
    )
    print(
        "platform_readiness: "
        f"{result.platform_readiness_percent:.2f}% {result.platform_readiness_grade}"
    )
    print(f"summary: {result.summary_path}")


if __name__ == "__main__":
    main()

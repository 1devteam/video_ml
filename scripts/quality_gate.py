from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

if __package__ in {None, ""}:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_demo import run_demo


GENERATED_PATHS = [
    Path("data/projects"),
    Path("data/style_bibles"),
    Path(".pytest_cache"),
    Path("video_ml.egg-info"),
    Path("exports"),
    Path("outputs/demo"),
]


@dataclass(frozen=True)
class GateStep:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class GateResult:
    steps: list[GateStep]

    @property
    def passed(self) -> bool:
        return all(step.passed for step in self.steps)

    def summary_lines(self) -> list[str]:
        lines = ["VIDEO_ML quality gate"]
        for step in self.steps:
            mark = "PASS" if step.passed else "FAIL"
            lines.append(f"{mark}: {step.name} — {step.detail}")
        lines.append(f"RESULT: {'PASS' if self.passed else 'FAIL'}")
        return lines


def run_quality_gate(skip_git_clean_check: bool = False) -> GateResult:
    steps: list[GateStep] = []

    tests = _run_command(["python", "-m", "pytest", "-q"])
    steps.append(tests)

    compile_step = _run_command(["python", "-m", "compileall", "."])
    steps.append(compile_step)

    demo_step = _run_demo_step()
    steps.append(demo_step)

    cleanup_step = cleanup_generated_artifacts()
    steps.append(cleanup_step)

    if not skip_git_clean_check:
        steps.append(check_git_clean())

    return GateResult(steps=steps)


def cleanup_generated_artifacts() -> GateStep:
    removed: list[str] = []
    for path in GENERATED_PATHS:
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            removed.append(str(path))

    detail = "removed " + ", ".join(removed) if removed else "nothing to remove"
    return GateStep(name="artifact_cleanup", passed=True, detail=detail)


def check_git_clean() -> GateStep:
    result = subprocess.run(
        ["git", "status", "--short"],
        check=False,
        text=True,
        capture_output=True,
    )

    output = result.stdout.strip()
    passed = result.returncode == 0 and output == ""
    detail = "working tree clean" if passed else output or result.stderr.strip()

    return GateStep(name="git_clean", passed=passed, detail=detail)


def _run_demo_step() -> GateStep:
    try:
        result = run_demo(scene_count=3, platform="YouTube")
    except Exception as exc:
        return GateStep(name="demo_pipeline", passed=False, detail=str(exc))

    passed = (
        result.manifest_readiness_percent == 100.0
        and result.platform_readiness_percent == 100.0
        and result.proof_zip.exists()
        and result.platform_zip.exists()
    )

    detail = (
        f"run_id={result.run_id}; "
        f"manifest={result.manifest_readiness_percent:.2f}% {result.manifest_readiness_grade}; "
        f"platform={result.platform_readiness_percent:.2f}% {result.platform_readiness_grade}"
    )

    return GateStep(name="demo_pipeline", passed=passed, detail=detail)


def _run_command(command: Sequence[str]) -> GateStep:
    result = subprocess.run(
        list(command),
        check=False,
        text=True,
        capture_output=True,
    )

    detail = _summarize_command_output(result.stdout, result.stderr)
    return GateStep(
        name=" ".join(command),
        passed=result.returncode == 0,
        detail=detail,
    )


def _summarize_command_output(stdout: str, stderr: str) -> str:
    combined = "\n".join(part for part in [stdout.strip(), stderr.strip()] if part).strip()
    if not combined:
        return "no output"

    lines = [line.strip() for line in combined.splitlines() if line.strip()]
    interesting = [
        line
        for line in lines
        if " passed" in line
        or " failed" in line
        or " error" in line.lower()
        or "Listing " in line
        or "Compiling " in line
    ]

    if interesting:
        return interesting[-1]

    return lines[-1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the VIDEO_ML local quality gate.")
    parser.add_argument(
        "--skip-git-clean-check",
        action="store_true",
        help="Skip final git status cleanliness check.",
    )
    args = parser.parse_args()

    result = run_quality_gate(skip_git_clean_check=args.skip_git_clean_check)

    for line in result.summary_lines():
        print(line)

    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

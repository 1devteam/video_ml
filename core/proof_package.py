from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.persistence import load_manifest


@dataclass(frozen=True)
class ProofPackage:
    run_id: str
    output_dir: Path
    files: list[Path]

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "output_dir": str(self.output_dir),
            "files": [str(path) for path in self.files],
        }


def export_proof_package(
    manifest_path: str | Path,
    output_root: str | Path = "exports/proof_packages",
) -> ProofPackage:
    manifest_source = Path(manifest_path)
    payload = load_manifest(manifest_source)
    run = payload["run"]
    run_id = run["id"]

    output_dir = Path(output_root) / run_id
    output_dir.mkdir(parents=True, exist_ok=True)

    files = [
        _write_story_brief(payload, output_dir),
        _write_pov_shift_map(payload, output_dir),
        _write_scene_cards(payload, output_dir),
        _write_dialogue_sheet(payload, output_dir),
        _write_shot_prompt_sheet(payload, output_dir),
        _write_style_bible(payload, output_dir),
    ]

    manifest_copy = output_dir / "manifest.json"
    shutil.copyfile(manifest_source, manifest_copy)
    files.append(manifest_copy)

    index_path = _write_index(payload, output_dir, files)
    files.append(index_path)

    return ProofPackage(run_id=run_id, output_dir=output_dir, files=files)


def _write_story_brief(payload: dict[str, Any], output_dir: Path) -> Path:
    run = payload["run"]
    active_pov = _character_name(run, run.get("current_pov_character_id"))

    content = [
        "# Story Brief",
        "",
        f"**Run ID:** `{run['id']}`",
        f"**Created:** {run['created_at']}",
        f"**Active POV at end:** {active_pov}",
        f"**Scene count:** {len(run.get('scenes', []))}",
        f"**POV shifts:** {len(run.get('pov_shifts', []))}",
        "",
        "## Story Seed",
        "",
        run["story_seed"],
        "",
        "## Proof Statement",
        "",
        "A story can move between characters without breaking engagement when every shift is justified by consequence, emotional pressure, and narrative necessity.",
        "",
        "## Characters",
        "",
    ]

    for character in run.get("characters", []):
        content.extend(
            [
                f"### {character['name']}",
                "",
                f"- Role: {character['role_label']}",
                f"- Alive: {character['alive']}",
                f"- Stake: {character['stake']}",
                f"- Emotion: {character['emotion']}",
                f"- Proximity: {character['proximity']}",
                f"- Knowledge: {character['knowledge']}",
                f"- Influence: {character['influence']}",
                "",
            ]
        )

    return _write(output_dir / "story_brief.md", "\n".join(content))


def _write_pov_shift_map(payload: dict[str, Any], output_dir: Path) -> Path:
    run = payload["run"]
    content = [
        "# POV Shift Map",
        "",
        "This file explains why the story moves from one perspective to another.",
        "",
    ]

    shifts = run.get("pov_shifts", [])
    if not shifts:
        content.append("No POV shifts occurred in this run.")
    else:
        for index, shift in enumerate(shifts, start=1):
            from_name = _character_name(run, shift["from_character_id"])
            to_name = _character_name(run, shift["to_character_id"])
            content.extend(
                [
                    f"## Shift {index}: {from_name} → {to_name}",
                    "",
                    shift["reason"],
                    "",
                    f"- Previous weight: {shift['previous_weight']}",
                    f"- New weight: {shift['new_weight']}",
                    f"- Trigger event: `{shift['trigger_event_id']}`",
                    "",
                ]
            )

    return _write(output_dir / "pov_shift_map.md", "\n".join(content))


def _write_scene_cards(payload: dict[str, Any], output_dir: Path) -> Path:
    run = payload["run"]
    content = ["# Scene Cards", ""]

    for scene in run.get("scenes", []):
        pov_name = _character_name(run, scene["pov_character_id"])
        content.extend(
            [
                f"## Scene {scene['index'] + 1}: {pov_name}",
                "",
                f"**Summary:** {scene['summary']}",
                "",
                f"**Objective:** {scene['objective']}",
                "",
                f"**Emotional target:** {scene['emotional_target']}",
                "",
                f"**Tension level:** {scene['tension_level']}",
                "",
                f"**Consequences created:** {', '.join(scene.get('consequences_created', [])) or 'None'}",
                "",
            ]
        )

    return _write(output_dir / "scene_cards.md", "\n".join(content))


def _write_dialogue_sheet(payload: dict[str, Any], output_dir: Path) -> Path:
    run = payload["run"]
    content = ["# Dialogue Sheet", ""]

    for scene in run.get("scenes", []):
        pov_name = _character_name(run, scene["pov_character_id"])
        content.extend([f"## Scene {scene['index'] + 1}: {pov_name}", ""])

        for line in scene.get("dialogue", []):
            character_name = _character_name(run, line["character_id"])
            content.extend(
                [
                    f"**{character_name}:** {line['text']}",
                    "",
                    f"_Subtext: {line['emotional_subtext']}_",
                    "",
                ]
            )

    return _write(output_dir / "dialogue_sheet.md", "\n".join(content))


def _write_shot_prompt_sheet(payload: dict[str, Any], output_dir: Path) -> Path:
    run = payload["run"]
    content = ["# Shot Prompt Sheet", ""]

    for scene in run.get("scenes", []):
        pov_name = _character_name(run, scene["pov_character_id"])
        content.extend([f"## Scene {scene['index'] + 1}: {pov_name}", ""])

        for shot_index, prompt in enumerate(scene.get("shot_prompts", []), start=1):
            content.extend(
                [
                    f"### Shot {shot_index}: {prompt['description']}",
                    "",
                    "**Prompt:**",
                    "",
                    prompt["prompt"],
                    "",
                    "**Negative prompt:**",
                    "",
                    prompt["negative_prompt"],
                    "",
                    "**Continuity notes:**",
                    "",
                    prompt["continuity_notes"],
                    "",
                ]
            )

    return _write(output_dir / "shot_prompt_sheet.md", "\n".join(content))


def _write_style_bible(payload: dict[str, Any], output_dir: Path) -> Path:
    style = payload.get("style_bible", {})
    content = ["# Style Bible", ""]

    for key, value in style.items():
        title = key.replace("_", " ").title()
        content.append(f"## {title}")
        content.append("")

        if isinstance(value, list):
            for item in value:
                content.append(f"- {item}")
        else:
            content.append(str(value))

        content.append("")

    return _write(output_dir / "style_bible.md", "\n".join(content))


def _write_index(payload: dict[str, Any], output_dir: Path, files: list[Path]) -> Path:
    run = payload["run"]

    content = [
        "# Proof Package Index",
        "",
        f"**Run ID:** `{run['id']}`",
        "",
        "## Files",
        "",
    ]

    for path in files:
        content.append(f"- [{path.name}](./{path.name})")

    content.extend(
        [
            "",
            "## How to Use",
            "",
            "Use this package as a pitch/proof artifact. It contains the story brief, POV movement logic, scene cards, dialogue, shot prompts, style bible, and source manifest.",
            "",
            "## Core Claim",
            "",
            "The system proves that narrative focus can move between characters while preserving engagement through consequence continuity.",
            "",
        ]
    )

    return _write(output_dir / "index.md", "\n".join(content))


def _character_name(run: dict[str, Any], character_id: str | None) -> str:
    if character_id is None:
        return "Unknown"

    for character in run.get("characters", []):
        if character["id"] == character_id:
            return character["name"]

    return f"Unknown ({character_id})"


def _write(path: Path, content: str) -> Path:
    path.write_text(content.rstrip() + "\n", encoding="utf-8")
    return path

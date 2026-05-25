from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_RUN_HISTORY_PATH = Path("data/projects/run_history.json")


@dataclass(frozen=True)
class RunHistoryEntry:
    run_id: str
    story_seed: str
    created_at: str
    manifest_path: str
    scene_count: int
    pov_shift_count: int
    active_pov_character_id: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "story_seed": self.story_seed,
            "created_at": self.created_at,
            "manifest_path": self.manifest_path,
            "scene_count": self.scene_count,
            "pov_shift_count": self.pov_shift_count,
            "active_pov_character_id": self.active_pov_character_id,
        }

    @classmethod
    def from_manifest(cls, manifest_path: str | Path) -> RunHistoryEntry:
        path = Path(manifest_path)
        payload = load_manifest(path)
        run = payload["run"]

        return cls(
            run_id=run["id"],
            story_seed=run["story_seed"],
            created_at=run["created_at"],
            manifest_path=str(path),
            scene_count=len(run.get("scenes", [])),
            pov_shift_count=len(run.get("pov_shifts", [])),
            active_pov_character_id=run.get("current_pov_character_id"),
        )


def load_manifest(manifest_path: str | Path) -> dict[str, Any]:
    path = Path(manifest_path)
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")

    payload = json.loads(path.read_text(encoding="utf-8"))

    if payload.get("kind") != "dynamic_narrative_story_run":
        raise ValueError(f"Unsupported manifest kind: {payload.get('kind')}")

    if "run" not in payload:
        raise ValueError("Invalid manifest: missing run payload")

    return payload


def load_run_history(history_path: str | Path = DEFAULT_RUN_HISTORY_PATH) -> list[RunHistoryEntry]:
    path = Path(history_path)
    if not path.exists():
        return []

    payload = json.loads(path.read_text(encoding="utf-8"))
    entries = payload.get("runs", [])

    return [
        RunHistoryEntry(
            run_id=item["run_id"],
            story_seed=item["story_seed"],
            created_at=item["created_at"],
            manifest_path=item["manifest_path"],
            scene_count=int(item["scene_count"]),
            pov_shift_count=int(item["pov_shift_count"]),
            active_pov_character_id=item.get("active_pov_character_id"),
        )
        for item in entries
    ]


def save_run_history(
    entries: list[RunHistoryEntry],
    history_path: str | Path = DEFAULT_RUN_HISTORY_PATH,
) -> Path:
    path = Path(history_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    deduped: dict[str, RunHistoryEntry] = {}
    for entry in entries:
        deduped[entry.run_id] = entry

    ordered = sorted(deduped.values(), key=lambda item: item.created_at, reverse=True)

    payload = {
        "schema_version": "1.0",
        "kind": "dynamic_narrative_run_history",
        "runs": [entry.to_dict() for entry in ordered],
    }

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def record_manifest_run(
    manifest_path: str | Path,
    history_path: str | Path = DEFAULT_RUN_HISTORY_PATH,
) -> RunHistoryEntry:
    entry = RunHistoryEntry.from_manifest(manifest_path)
    history = load_run_history(history_path)
    history.append(entry)
    save_run_history(history, history_path)
    return entry


def list_manifest_files(manifest_dir: str | Path = "outputs/manifests") -> list[Path]:
    path = Path(manifest_dir)
    if not path.exists():
        return []

    return sorted(path.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True)

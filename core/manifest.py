from __future__ import annotations

import json
from pathlib import Path

from core.models import StoryRun


def export_manifest(story_run: StoryRun, output_dir: str = "outputs/manifests") -> Path:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    path = target_dir / f"{story_run.id}.json"

    payload = {
        "schema_version": "1.0",
        "kind": "dynamic_narrative_story_run",
        "run": story_run.to_dict(),
    }

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path

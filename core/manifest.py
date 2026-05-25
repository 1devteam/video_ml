from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from core.models import StoryRun
from core.style_bible import StyleBible


def export_manifest(
    story_run: StoryRun,
    output_dir: str = "outputs/manifests",
    style_bible: StyleBible | None = None,
) -> Path:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    path = target_dir / f"{story_run.id}.json"

    payload: dict[str, Any] = {
        "schema_version": "1.1",
        "kind": "dynamic_narrative_story_run",
        "run": story_run.to_dict(),
    }

    if style_bible is not None:
        payload["style_bible"] = style_bible.to_dict()

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path

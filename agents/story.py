from __future__ import annotations

from core.narrative_engine import NarrativeEngine
from core.manifest import export_manifest
from utils import logger


def generate_story_run(story_seed: str, scene_count: int = 5):
    engine = NarrativeEngine()
    run = engine.generate_run(story_seed=story_seed, scene_count=scene_count)
    manifest_path = export_manifest(run)
    return run, manifest_path


def register(bus):
    def handler(payload):
        story_seed = payload.get(
            "story_seed",
            "A woman finds an object that pulls multiple people into a moving consequence.",
        )
        scene_count = int(payload.get("scene_count", 5))

        logger.log("StoryAgent", f"Generating story run with {scene_count} scenes.")
        run, manifest_path = generate_story_run(story_seed, scene_count)
        bus.emit("story_run_ready", {"run": run, "manifest_path": str(manifest_path)})

    bus.subscribe("story_requested", handler)

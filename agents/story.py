from __future__ import annotations

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.persistence import record_manifest_run
from core.style_bible import default_style_bible
from utils import logger


def generate_story_run(story_seed: str, scene_count: int = 5, style_bible=None):
    engine = NarrativeEngine()
    style_bible = style_bible or default_style_bible()

    run = engine.generate_run(story_seed=story_seed, scene_count=scene_count)
    enrich_run_dialogue(run, style_bible)
    enrich_run_shot_prompts(run, style_bible)

    manifest_path = export_manifest(run, style_bible=style_bible)
    record_manifest_run(manifest_path)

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

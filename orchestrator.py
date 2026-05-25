from __future__ import annotations

from agents import pov, story
from utils import logger
from utils.bus import Bus


def main() -> None:
    logger.log("Orchestrator", "Starting Dynamic Narrative Engine pipeline.")

    bus = Bus()
    story.register(bus)
    pov.register(bus)

    def on_story_run_ready(payload):
        run = payload["run"]
        manifest_path = payload["manifest_path"]

        logger.log("Orchestrator", f"Story run created: {run.id}")
        logger.log("Orchestrator", f"Scenes: {len(run.scenes)}")
        logger.log("Orchestrator", f"POV shifts: {len(run.pov_shifts)}")
        logger.log("Orchestrator", f"Manifest: {manifest_path}")

        for shift in run.pov_shifts:
            logger.log("POVShift", shift.reason)

    def on_pov_summary_ready(summary):
        logger.log("POVSummary", f"{summary}")

    bus.subscribe("story_run_ready", on_story_run_ready)
    bus.subscribe("pov_summary_ready", on_pov_summary_ready)

    bus.emit(
        "story_requested",
        {
            "story_seed": (
                "A shop owner picks up a sealed drive after a courier falls, "
                "and the story follows whoever carries the strongest consequence."
            ),
            "scene_count": 5,
        },
    )


if __name__ == "__main__":
    main()

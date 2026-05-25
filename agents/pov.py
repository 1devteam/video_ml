from __future__ import annotations

from core.scoring import narrative_weight, rank_characters


def summarize_pov_state(run) -> list[dict[str, object]]:
    return [
        {
            "id": character.id,
            "name": character.name,
            "weight": narrative_weight(character),
            "unresolved_consequences": list(character.unresolved_consequences),
        }
        for character, _weight in rank_characters(run.characters)
    ]


def register(bus):
    def handler(payload):
        run = payload["run"]
        bus.emit("pov_summary_ready", summarize_pov_state(run))

    bus.subscribe("story_run_ready", handler)

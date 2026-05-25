from __future__ import annotations

from core.models import Character


def narrative_weight(character: Character) -> float:
    if not character.alive:
        return -1.0

    consequence_pressure = len(character.unresolved_consequences) * 1.75

    return round(
        (character.stake * 2.0)
        + (character.proximity * 2.0)
        + (character.knowledge * 1.5)
        + (character.emotion * 1.25)
        + (character.influence * 2.0)
        + (character.audience_attachment * 1.0)
        + consequence_pressure,
        3,
    )


def rank_characters(characters: list[Character]) -> list[tuple[Character, float]]:
    ranked = [(character, narrative_weight(character)) for character in characters]
    return sorted(ranked, key=lambda item: item[1], reverse=True)


def select_pov(characters: list[Character]) -> Character:
    live_characters = [character for character in characters if character.alive]
    if not live_characters:
        raise ValueError("Cannot select POV: no living characters available.")
    return rank_characters(live_characters)[0][0]


def should_shift_pov(current: Character, candidate: Character, margin: float = 1.0) -> bool:
    return narrative_weight(candidate) >= narrative_weight(current) + margin


def explain_shift(current: Character, candidate: Character) -> str:
    current_weight = narrative_weight(current)
    candidate_weight = narrative_weight(candidate)

    return (
        f"The story shifts from {current.name} to {candidate.name} because "
        f"{current.name} can no longer carry the active consequence. "
        f"{candidate.name}'s perspective is now where the story must continue; "
        f"without that shift, the narrative would stall. "
        f"Internal weights: {current_weight} → {candidate_weight}."
    )

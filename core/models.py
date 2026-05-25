from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Character:
    id: str
    name: str
    role_label: str
    alive: bool = True
    stake: float = 1.0
    emotion: float = 1.0
    proximity: float = 1.0
    knowledge: float = 1.0
    influence: float = 1.0
    audience_attachment: float = 1.0
    unresolved_consequences: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "role_label": self.role_label,
            "alive": self.alive,
            "stake": self.stake,
            "emotion": self.emotion,
            "proximity": self.proximity,
            "knowledge": self.knowledge,
            "influence": self.influence,
            "audience_attachment": self.audience_attachment,
            "unresolved_consequences": list(self.unresolved_consequences),
        }


@dataclass
class Consequence:
    id: str
    source_event_id: str
    description: str
    owner_character_id: str | None
    affected_character_ids: list[str]
    intensity: float
    resolved: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "source_event_id": self.source_event_id,
            "description": self.description,
            "owner_character_id": self.owner_character_id,
            "affected_character_ids": list(self.affected_character_ids),
            "intensity": self.intensity,
            "resolved": self.resolved,
        }


@dataclass
class StoryEvent:
    id: str
    title: str
    description: str
    source_character_id: str | None
    affected_character_ids: list[str]
    tension_delta: float
    emotional_delta: float
    consequence_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "source_character_id": self.source_character_id,
            "affected_character_ids": list(self.affected_character_ids),
            "tension_delta": self.tension_delta,
            "emotional_delta": self.emotional_delta,
            "consequence_ids": list(self.consequence_ids),
        }


@dataclass
class DialogueLine:
    character_id: str
    text: str
    emotional_subtext: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "character_id": self.character_id,
            "text": self.text,
            "emotional_subtext": self.emotional_subtext,
        }


@dataclass
class ShotPrompt:
    description: str
    prompt: str
    negative_prompt: str
    continuity_notes: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "description": self.description,
            "prompt": self.prompt,
            "negative_prompt": self.negative_prompt,
            "continuity_notes": self.continuity_notes,
        }


@dataclass
class Scene:
    id: str
    index: int
    pov_character_id: str
    summary: str
    objective: str
    emotional_target: str
    tension_level: float
    dialogue: list[DialogueLine] = field(default_factory=list)
    shot_prompts: list[ShotPrompt] = field(default_factory=list)
    consequences_created: list[str] = field(default_factory=list)
    consequences_resolved: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "index": self.index,
            "pov_character_id": self.pov_character_id,
            "summary": self.summary,
            "objective": self.objective,
            "emotional_target": self.emotional_target,
            "tension_level": self.tension_level,
            "dialogue": [line.to_dict() for line in self.dialogue],
            "shot_prompts": [prompt.to_dict() for prompt in self.shot_prompts],
            "consequences_created": list(self.consequences_created),
            "consequences_resolved": list(self.consequences_resolved),
        }


@dataclass
class POVShift:
    from_character_id: str
    to_character_id: str
    reason: str
    previous_weight: float
    new_weight: float
    trigger_event_id: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_character_id": self.from_character_id,
            "to_character_id": self.to_character_id,
            "reason": self.reason,
            "previous_weight": self.previous_weight,
            "new_weight": self.new_weight,
            "trigger_event_id": self.trigger_event_id,
        }


@dataclass
class StoryRun:
    id: str
    story_seed: str
    created_at: str
    characters: list[Character]
    events: list[StoryEvent] = field(default_factory=list)
    consequences: list[Consequence] = field(default_factory=list)
    scenes: list[Scene] = field(default_factory=list)
    pov_shifts: list[POVShift] = field(default_factory=list)
    current_pov_character_id: str | None = None
    tension_level: float = 1.0

    def character_by_id(self, character_id: str) -> Character:
        for character in self.characters:
            if character.id == character_id:
                return character
        raise ValueError(f"Unknown character id: {character_id}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "story_seed": self.story_seed,
            "created_at": self.created_at,
            "current_pov_character_id": self.current_pov_character_id,
            "tension_level": self.tension_level,
            "characters": [character.to_dict() for character in self.characters],
            "events": [event.to_dict() for event in self.events],
            "consequences": [consequence.to_dict() for consequence in self.consequences],
            "scenes": [scene.to_dict() for scene in self.scenes],
            "pov_shifts": [shift.to_dict() for shift in self.pov_shifts],
        }

from __future__ import annotations

from core.models import (
    Character,
    Consequence,
    DialogueLine,
    POVShift,
    Scene,
    ShotPrompt,
    StoryEvent,
    StoryRun,
    new_id,
    utc_now_iso,
)
from core.scoring import explain_shift, narrative_weight, select_pov, should_shift_pov


class NarrativeEngine:
    def create_run(self, story_seed: str) -> StoryRun:
        characters = [
            Character(
                id=new_id("char"),
                name="Maya",
                role_label="shop owner pulled into the event",
                stake=3.0,
                emotion=2.5,
                proximity=3.0,
                knowledge=1.0,
                influence=2.0,
                audience_attachment=2.0,
            ),
            Character(
                id=new_id("char"),
                name="Eli",
                role_label="runner who understands part of the danger",
                stake=2.0,
                emotion=2.0,
                proximity=2.0,
                knowledge=2.5,
                influence=2.0,
                audience_attachment=1.0,
            ),
            Character(
                id=new_id("char"),
                name="The Caller",
                role_label="remote observer with hidden knowledge",
                stake=2.5,
                emotion=1.5,
                proximity=1.0,
                knowledge=4.0,
                influence=3.0,
                audience_attachment=0.5,
            ),
        ]

        run = StoryRun(
            id=new_id("run"),
            story_seed=story_seed,
            created_at=utc_now_iso(),
            characters=characters,
            current_pov_character_id=characters[0].id,
            tension_level=2.0,
        )

        return run

    def generate_run(self, story_seed: str, scene_count: int = 5) -> StoryRun:
        if scene_count < 1:
            raise ValueError("scene_count must be at least 1.")

        run = self.create_run(story_seed)

        for index in range(scene_count):
            self._advance_scene(run, index=index)

        return run

    def _advance_scene(self, run: StoryRun, index: int) -> None:
        current = run.character_by_id(run.current_pov_character_id or "")
        event = self._create_event(run, current, index)
        consequence = self._create_consequence(run, event, current, index)

        event.consequence_ids.append(consequence.id)
        run.events.append(event)
        run.consequences.append(consequence)

        self._apply_event_pressure(run, event, consequence, index)

        scene = self._create_scene(run, current, event, consequence, index)
        run.scenes.append(scene)

        candidate = select_pov(run.characters)

        if candidate.id != current.id and should_shift_pov(current, candidate):
            shift = POVShift(
                from_character_id=current.id,
                to_character_id=candidate.id,
                reason=explain_shift(current, candidate),
                previous_weight=narrative_weight(current),
                new_weight=narrative_weight(candidate),
                trigger_event_id=event.id,
            )
            run.pov_shifts.append(shift)
            run.current_pov_character_id = candidate.id

    def _create_event(self, run: StoryRun, current: Character, index: int) -> StoryEvent:
        titles = [
            "The object changes hands",
            "Control breaks",
            "The hidden observer reacts",
            "A consequence finds a new owner",
            "The story refuses to reset",
        ]

        title = titles[index % len(titles)]
        description = (
            f"{current.name} acts under pressure while the unresolved story seed continues: "
            f"{run.story_seed}"
        )

        affected = [character.id for character in run.characters if character.alive]

        return StoryEvent(
            id=new_id("event"),
            title=title,
            description=description,
            source_character_id=current.id,
            affected_character_ids=affected,
            tension_delta=1.0 + (index * 0.25),
            emotional_delta=0.75 + (index * 0.2),
        )

    def _create_consequence(
        self,
        run: StoryRun,
        event: StoryEvent,
        current: Character,
        index: int,
    ) -> Consequence:
        target = self._next_character_after(run.characters, current)

        return Consequence(
            id=new_id("cons"),
            source_event_id=event.id,
            description=(
                f"{event.title} leaves {target.name} carrying the next unresolved pressure."
            ),
            owner_character_id=target.id,
            affected_character_ids=event.affected_character_ids,
            intensity=1.5 + index,
            resolved=False,
        )

    def _apply_event_pressure(
        self,
        run: StoryRun,
        event: StoryEvent,
        consequence: Consequence,
        index: int,
    ) -> None:
        run.tension_level += event.tension_delta

        for character in run.characters:
            if character.id == consequence.owner_character_id:
                character.unresolved_consequences.append(consequence.id)
                character.stake += 1.0 + (index * 0.1)
                character.emotion += 0.75
                character.proximity += 0.5
                character.influence += 0.4
            elif character.id in event.affected_character_ids:
                character.emotion += 0.2
                character.audience_attachment += 0.1

            if character.name == "The Caller" and index >= 2:
                character.knowledge += 0.5
                character.influence += 0.5

    def _create_scene(
        self,
        run: StoryRun,
        current: Character,
        event: StoryEvent,
        consequence: Consequence,
        index: int,
    ) -> Scene:
        owner_name = (
            run.character_by_id(consequence.owner_character_id).name
            if consequence.owner_character_id
            else "unknown"
        )

        dialogue = [
            DialogueLine(
                character_id=current.id,
                text="This does not stop with me.",
                emotional_subtext="control slipping into recognition",
            ),
            DialogueLine(
                character_id=consequence.owner_character_id or current.id,
                text="Then it is already moving.",
                emotional_subtext="fear turning into responsibility",
            ),
        ]

        shot_prompts = [
            ShotPrompt(
                description="POV pressure shot",
                prompt=(
                    "cinematic handheld close shot, tense atmosphere, character under pressure, "
                    "low light, realistic film grain, shallow depth of field"
                ),
                negative_prompt="cartoon, comedy, bright cheerful lighting, low detail",
                continuity_notes=f"Keep focus on {current.name}; consequence is moving toward {owner_name}.",
            ),
            ShotPrompt(
                description="Consequence transfer shot",
                prompt=(
                    "cinematic object or glance transfer between characters, suspenseful pacing, "
                    "dramatic shadows, emotional tension"
                ),
                negative_prompt="random cut, unclear geography, exaggerated expression",
                continuity_notes="The audience must understand why attention is transferring.",
            ),
        ]

        return Scene(
            id=new_id("scene"),
            index=index,
            pov_character_id=current.id,
            summary=(
                f"{current.name} carries the active scene until {event.title.lower()} "
                f"pushes consequence toward {owner_name}."
            ),
            objective="Prove that tension carries forward without resetting.",
            emotional_target="pressure, uncertainty, emotional transfer",
            tension_level=run.tension_level,
            dialogue=dialogue,
            shot_prompts=shot_prompts,
            consequences_created=[consequence.id],
        )

    def _next_character_after(self, characters: list[Character], current: Character) -> Character:
        live = [character for character in characters if character.alive]
        current_index = next(
            (index for index, character in enumerate(live) if character.id == current.id),
            0,
        )
        return live[(current_index + 1) % len(live)]

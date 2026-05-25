from __future__ import annotations

from core.models import DialogueLine, Scene, StoryRun
from core.style_bible import StyleBible, default_style_bible


def generate_dialogue_for_scene(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible | None = None,
) -> list[DialogueLine]:
    style = style_bible or default_style_bible()
    pov = run.character_by_id(scene.pov_character_id)

    consequence_id = scene.consequences_created[0] if scene.consequences_created else None
    consequence = next(
        (
            item
            for item in run.consequences
            if consequence_id is not None and item.id == consequence_id
        ),
        None,
    )

    if consequence and consequence.owner_character_id:
        owner = run.character_by_id(consequence.owner_character_id)
    else:
        owner = pov

    pressure_line = _compress_line(
        f"{pov.name}: I can feel it moving past me.",
        style.dialogue_rules,
    )
    transfer_line = _compress_line(
        f"{owner.name}: Then stop holding it like it still belongs to you.",
        style.dialogue_rules,
    )
    consequence_line = _compress_line(
        f"{pov.name}: If I let go, it becomes real for someone else.",
        style.dialogue_rules,
    )

    return [
        DialogueLine(
            character_id=pov.id,
            text=pressure_line,
            emotional_subtext="recognition that control is failing",
        ),
        DialogueLine(
            character_id=owner.id,
            text=transfer_line,
            emotional_subtext="responsibility crossing into the next perspective",
        ),
        DialogueLine(
            character_id=pov.id,
            text=consequence_line,
            emotional_subtext="fear of consequence transfer",
        ),
    ]


def enrich_run_dialogue(
    run: StoryRun,
    style_bible: StyleBible | None = None,
) -> StoryRun:
    style = style_bible or default_style_bible()

    for scene in run.scenes:
        scene.dialogue = generate_dialogue_for_scene(run, scene, style)

    return run


def _compress_line(line: str, dialogue_rules: list[str]) -> str:
    # Phase 2 deterministic placeholder: this enforces the contract without external LLM calls.
    # Later phases can replace this with an LLM adapter while preserving the same return schema.
    _ = dialogue_rules
    return line

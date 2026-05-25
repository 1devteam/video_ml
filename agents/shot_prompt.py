from __future__ import annotations

from core.models import Scene, ShotPrompt, StoryRun
from core.style_bible import StyleBible, default_style_bible


def generate_shot_prompts_for_scene(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible | None = None,
) -> list[ShotPrompt]:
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

    base_style = (
        f"{style.visual_style}, {style.camera_language}, {style.lighting}, "
        f"palette: {', '.join(style.color_palette)}"
    )

    return [
        ShotPrompt(
            description="Active POV pressure frame",
            prompt=(
                f"{base_style}. Cinematic close tracking shot on {pov.name}, "
                f"showing pressure and consequence in their expression. "
                f"Scene objective: {scene.objective}."
            ),
            negative_prompt=", ".join(style.negative_style_rules),
            continuity_notes=(
                f"{pov.name} is the active perspective. The shot must clearly show "
                "why the story is still attached to this character."
            ),
        ),
        ShotPrompt(
            description="Consequence transfer frame",
            prompt=(
                f"{base_style}. Suspenseful two-character composition connecting "
                f"{pov.name} to {owner.name}. Use blocking, eyeline, object position, "
                "or sound cue to show the story preparing to move."
            ),
            negative_prompt=", ".join(style.negative_style_rules),
            continuity_notes=(
                f"The audience must understand that consequence is transferring from "
                f"{pov.name} toward {owner.name} without needing exposition."
            ),
        ),
        ShotPrompt(
            description="Emotional echo frame",
            prompt=(
                f"{base_style}. Quiet aftermath insert shot, unresolved tension, "
                "emotion carrying forward instead of resetting, cinematic realism."
            ),
            negative_prompt=", ".join(style.negative_style_rules),
            continuity_notes=(
                "This shot preserves emotional continuity after the scene's pressure point."
            ),
        ),
    ]


def enrich_run_shot_prompts(
    run: StoryRun,
    style_bible: StyleBible | None = None,
) -> StoryRun:
    style = style_bible or default_style_bible()

    for scene in run.scenes:
        scene.shot_prompts = generate_shot_prompts_for_scene(run, scene, style)

    return run

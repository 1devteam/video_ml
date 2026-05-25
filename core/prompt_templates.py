from __future__ import annotations

from dataclasses import dataclass

from core.models import Scene, StoryRun
from core.style_bible import StyleBible


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    system_prompt: str
    user_prompt: str
    response_format: str = "text"


def build_scene_expansion_prompt(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible,
) -> PromptTemplate:
    pov = run.character_by_id(scene.pov_character_id)

    system_prompt = (
        "You are a cinematic narrative engine. Expand scenes without breaking "
        "POV continuity, emotional consequence, or story logic."
    )

    user_prompt = "\n".join(
        [
            f"Story seed: {run.story_seed}",
            f"Scene index: {scene.index}",
            f"POV character: {pov.name}",
            f"Scene summary: {scene.summary}",
            f"Objective: {scene.objective}",
            f"Emotional target: {scene.emotional_target}",
            f"Style tone: {style_bible.tone}",
            f"Visual style: {style_bible.visual_style}",
            "Task: write a concise cinematic expansion that preserves narrative transfer logic.",
        ]
    )

    return PromptTemplate(
        name="scene_expansion",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format="scene_expansion_text",
    )


def build_dialogue_pressure_prompt(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible,
) -> PromptTemplate:
    pov = run.character_by_id(scene.pov_character_id)

    system_prompt = (
        "You write pressure-driven dialogue. Every line must reveal emotion, conflict, "
        "knowledge gap, or consequence transfer."
    )

    user_prompt = "\n".join(
        [
            f"Story seed: {run.story_seed}",
            f"POV character: {pov.name}",
            f"Scene summary: {scene.summary}",
            f"Dialogue rules: {'; '.join(style_bible.dialogue_rules)}",
            "Task: produce short dialogue lines that preserve pressure and continuity.",
        ]
    )

    return PromptTemplate(
        name="dialogue_pressure",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format="dialogue_lines",
    )


def build_shot_prompt_expansion_prompt(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible,
) -> PromptTemplate:
    pov = run.character_by_id(scene.pov_character_id)

    system_prompt = (
        "You generate AI video prompts with strict continuity. Prompts must be usable "
        "for cinematic image/video generation."
    )

    user_prompt = "\n".join(
        [
            f"POV character: {pov.name}",
            f"Scene summary: {scene.summary}",
            f"Camera language: {style_bible.camera_language}",
            f"Lighting: {style_bible.lighting}",
            f"Color palette: {', '.join(style_bible.color_palette)}",
            f"Negative rules: {'; '.join(style_bible.negative_style_rules)}",
            "Task: create production-ready shot prompt language.",
        ]
    )

    return PromptTemplate(
        name="shot_prompt_expansion",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format="shot_prompt_text",
    )

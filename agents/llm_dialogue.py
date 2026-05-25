from __future__ import annotations

from core.llm import LLMAdapter, LLMRequest, MockLLMAdapter
from core.models import Scene, StoryRun
from core.prompt_templates import build_dialogue_pressure_prompt
from core.style_bible import StyleBible, default_style_bible


def generate_dialogue_expansion(
    run: StoryRun,
    scene: Scene,
    style_bible: StyleBible | None = None,
    adapter: LLMAdapter | None = None,
) -> str:
    style = style_bible or default_style_bible()
    llm = adapter or MockLLMAdapter()
    template = build_dialogue_pressure_prompt(run, scene, style)

    response = llm.generate(
        LLMRequest(
            system_prompt=template.system_prompt,
            user_prompt=template.user_prompt,
            response_format=template.response_format,
            temperature=0.2,
        )
    )

    return response.content

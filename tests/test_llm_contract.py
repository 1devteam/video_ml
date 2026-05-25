from __future__ import annotations

from agents.llm_dialogue import generate_dialogue_expansion
from agents.llm_scene import generate_scene_expansion
from agents.llm_shot_prompt import generate_shot_prompt_expansion
from core.llm import LLMRequest, MockLLMAdapter, fingerprint_request
from core.narrative_engine import NarrativeEngine
from core.prompt_templates import (
    build_dialogue_pressure_prompt,
    build_scene_expansion_prompt,
    build_shot_prompt_expansion_prompt,
)
from core.style_bible import default_style_bible


def test_mock_llm_adapter_is_deterministic():
    adapter = MockLLMAdapter()
    request = LLMRequest(
        system_prompt="system",
        user_prompt="user",
        response_format="json",
        temperature=0.1,
    )

    first = adapter.generate(request)
    second = adapter.generate(request)

    assert first == second
    assert first.provider == "mock"
    assert first.model == "offline-deterministic-v1"
    assert first.request_fingerprint == fingerprint_request(request)


def test_prompt_templates_include_story_and_style_context():
    engine = NarrativeEngine()
    run = engine.generate_run("LLM prompt proof story.", scene_count=1)
    scene = run.scenes[0]
    style = default_style_bible()

    scene_template = build_scene_expansion_prompt(run, scene, style)
    dialogue_template = build_dialogue_pressure_prompt(run, scene, style)
    shot_template = build_shot_prompt_expansion_prompt(run, scene, style)

    assert run.story_seed in scene_template.user_prompt
    assert scene.summary in dialogue_template.user_prompt
    assert style.camera_language in shot_template.user_prompt
    assert scene_template.response_format == "scene_expansion_text"
    assert dialogue_template.response_format == "dialogue_lines"
    assert shot_template.response_format == "shot_prompt_text"


def test_llm_scene_dialogue_and_shot_expansions_run_offline():
    engine = NarrativeEngine()
    run = engine.generate_run("Offline LLM boundary proof story.", scene_count=1)
    scene = run.scenes[0]

    scene_text = generate_scene_expansion(run, scene)
    dialogue_text = generate_dialogue_expansion(run, scene)
    shot_text = generate_shot_prompt_expansion(run, scene)

    assert scene_text.startswith("[mock:")
    assert dialogue_text.startswith("[mock:")
    assert shot_text.startswith("[mock:")
    assert "Format=scene_expansion_text" in scene_text
    assert "Format=dialogue_lines" in dialogue_text
    assert "Format=shot_prompt_text" in shot_text

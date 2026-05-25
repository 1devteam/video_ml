from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    import streamlit as st
except ModuleNotFoundError:  # pragma: no cover - tested as import fallback only
    st = None  # type: ignore[assignment]

from agents.story import generate_story_run
from agents.pov import summarize_pov_state
from core.style_bible import default_style_bible
from core.persistence import load_run_history, load_manifest, list_manifest_files
from core.proof_package import export_proof_package


DEFAULT_STORY_SEED = (
    "A shop owner picks up a sealed drive after a courier falls, and the story "
    "follows whoever carries the strongest consequence."
)


def build_ui_state(story_seed: str = DEFAULT_STORY_SEED, scene_count: int = 5) -> dict[str, Any]:
    """Create a UI-safe story run payload without requiring Streamlit runtime."""
    run, manifest_path = generate_story_run(story_seed=story_seed, scene_count=scene_count)
    style_bible = default_style_bible()

    return {
        "run": run,
        "manifest_path": str(manifest_path),
        "pov_summary": summarize_pov_state(run),
        "style_bible": style_bible,
    }


def render_app() -> None:
    if st is None:
        raise RuntimeError(
            "Streamlit is not installed. Install dev dependencies with: "
            "python -m pip install -e '.[dev]'"
        )

    st.set_page_config(
        page_title="VIDEO_ML Control Room",
        page_icon="🎬",
        layout="wide",
    )

    st.title("VIDEO_ML Dynamic Narrative Engine")
    st.caption("AI-native story flow control room — consequence, POV, emotion, dialogue, and shot prompts.")

    with st.sidebar:
        st.header("Story Builder")
        story_seed = st.text_area("Story seed", value=DEFAULT_STORY_SEED, height=150)
        scene_count = st.slider("Scene count", min_value=1, max_value=12, value=5)
        generate = st.button("Generate Story Run", type="primary")

    if "ui_state" not in st.session_state or generate:
        st.session_state["ui_state"] = build_ui_state(story_seed=story_seed, scene_count=scene_count)

    state = st.session_state["ui_state"]
    run = state["run"]
    manifest_path = state["manifest_path"]
    pov_summary = state["pov_summary"]
    style_bible = state["style_bible"]

    st.subheader("Run Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Run", run.id)
    col2.metric("Scenes", len(run.scenes))
    col3.metric("POV Shifts", len(run.pov_shifts))
    col4.metric("Tension", f"{run.tension_level:.2f}")

    st.info(f"Manifest exported to: `{manifest_path}`")

    (
        tab_overview,
        tab_characters,
        tab_shifts,
        tab_scenes,
        tab_style,
        tab_history,
        tab_export,
        tab_manifest,
    ) = st.tabs(
        [
            "Overview",
            "Character Pressure",
            "POV Shift Map",
            "Scene Cards",
            "Style Bible",
            "Run History",
            "Proof Export",
            "Manifest",
        ]
    )

    with tab_overview:
        st.markdown("### Story Seed")
        st.write(run.story_seed)

        st.markdown("### Current Active POV")
        if run.current_pov_character_id:
            active = run.character_by_id(run.current_pov_character_id)
            st.write(f"**{active.name}** — {active.role_label}")

        st.markdown("### Product Proof")
        st.success("A story can move between people without breaking engagement.")

    with tab_characters:
        st.markdown("### Character Pressure Board")
        for item in pov_summary:
            with st.container(border=True):
                st.markdown(f"#### {item['name']}")
                st.progress(min(float(item["weight"]) / 50.0, 1.0))
                st.write(f"**Narrative weight:** {item['weight']}")
                st.write(f"**Unresolved consequences:** {len(item['unresolved_consequences'])}")
                if item["unresolved_consequences"]:
                    st.code(json.dumps(item["unresolved_consequences"], indent=2))

    with tab_shifts:
        st.markdown("### POV Shift Map")
        if not run.pov_shifts:
            st.warning("No POV shifts occurred in this run.")
        else:
            for index, shift in enumerate(run.pov_shifts, start=1):
                from_character = run.character_by_id(shift.from_character_id)
                to_character = run.character_by_id(shift.to_character_id)
                with st.container(border=True):
                    st.markdown(f"#### Shift {index}: {from_character.name} → {to_character.name}")
                    st.write(shift.reason)
                    st.write(f"**Internal weight change:** {shift.previous_weight} → {shift.new_weight}")

    with tab_scenes:
        st.markdown("### Scene Cards")
        for scene in run.scenes:
            pov = run.character_by_id(scene.pov_character_id)
            with st.expander(f"Scene {scene.index + 1}: POV — {pov.name}", expanded=scene.index == 0):
                st.write(f"**Summary:** {scene.summary}")
                st.write(f"**Objective:** {scene.objective}")
                st.write(f"**Emotional target:** {scene.emotional_target}")
                st.write(f"**Tension level:** {scene.tension_level:.2f}")

                st.markdown("#### Dialogue")
                for line in scene.dialogue:
                    character = run.character_by_id(line.character_id)
                    st.markdown(f"**{character.name}:** {line.text}")
                    st.caption(line.emotional_subtext)

                st.markdown("#### Shot Prompts")
                for prompt in scene.shot_prompts:
                    with st.container(border=True):
                        st.markdown(f"**{prompt.description}**")
                        st.write(prompt.prompt)
                        st.caption(f"Continuity: {prompt.continuity_notes}")
                        st.caption(f"Negative prompt: {prompt.negative_prompt}")

    with tab_style:
        st.markdown("### Style Bible")
        st.json(style_bible.to_dict())


    with tab_history:
        st.markdown("### Run History")
        history = load_run_history()
        manifest_files = list_manifest_files()

        if not history:
            st.warning("No saved run history yet. Generate a story run to create history.")
        else:
            for entry in history:
                with st.container(border=True):
                    st.markdown(f"#### {entry.run_id}")
                    st.write(f"**Created:** {entry.created_at}")
                    st.write(f"**Scenes:** {entry.scene_count}")
                    st.write(f"**POV shifts:** {entry.pov_shift_count}")
                    st.write(f"**Manifest:** `{entry.manifest_path}`")
                    st.caption(entry.story_seed)

        st.markdown("### Manifest Files")
        if not manifest_files:
            st.info("No manifest files found.")
        else:
            selected_manifest = st.selectbox(
                "Inspect saved manifest",
                options=[str(path) for path in manifest_files],
            )
            if selected_manifest:
                try:
                    st.json(load_manifest(selected_manifest))
                except Exception as exc:  # pragma: no cover - UI guard
                    st.error(f"Failed to load manifest: {exc}")



    with tab_export:
        st.markdown("### Proof Package Export")
        st.write(
            "Export a shareable proof package containing the story brief, POV map, scene cards, "
            "dialogue sheet, shot prompt sheet, style bible, and manifest."
        )

        if st.button("Export Current Run Proof Package"):
            try:
                package = export_proof_package(manifest_path)
                st.success(f"Proof package exported to: `{package.output_dir}`")
                st.json(package.to_dict())
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to export proof package: {exc}")


    with tab_manifest:
        st.markdown("### Manifest Viewer")
        path = Path(manifest_path)
        if path.exists():
            st.json(json.loads(path.read_text(encoding="utf-8")))
        else:
            st.warning("Manifest file not found on disk.")


if __name__ == "__main__":
    render_app()

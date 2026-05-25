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
from core.platform_package import export_platform_package
from core.thumbnail import export_thumbnail_from_plan
from core.readiness_score import score_manifest_readiness, score_platform_package_readiness, write_readiness_report
from core.archive_export import export_directory_zip
from core.project_profile import (
    create_project_profile,
    ensure_default_project_profile,
    list_project_profiles,
    load_style_bible,
    save_style_bible,
)


DEFAULT_STORY_SEED = (
    "A shop owner picks up a sealed drive after a courier falls, and the story "
    "follows whoever carries the strongest consequence."
)


def build_ui_state(
    story_seed: str = DEFAULT_STORY_SEED,
    scene_count: int = 5,
    style_bible=None,
) -> dict[str, Any]:
    """Create a UI-safe story run payload without requiring Streamlit runtime."""
    style_bible = style_bible or default_style_bible()
    run, manifest_path = generate_story_run(
        story_seed=story_seed,
        scene_count=scene_count,
        style_bible=style_bible,
    )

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

    ensure_default_project_profile()
    profiles = list_project_profiles()
    profile_names = [profile.name for profile in profiles]
    selected_profile_name = profile_names[0] if profile_names else "Consequence Flow Proof"

    with st.sidebar:
        st.header("Project Profile")
        selected_profile_name = st.selectbox("Active project", profile_names, index=0)
        selected_profile = next(profile for profile in profiles if profile.name == selected_profile_name)
        active_style_bible = load_style_bible(selected_profile.style_bible_id)

        st.caption(selected_profile.logline)

        st.header("Story Builder")
        story_seed = st.text_area("Story seed", value=selected_profile.story_seed, height=150)
        scene_count = st.slider(
            "Scene count",
            min_value=1,
            max_value=12,
            value=selected_profile.default_scene_count,
        )
        generate = st.button("Generate Story Run", type="primary")

    if "ui_state" not in st.session_state or generate:
        st.session_state["ui_state"] = build_ui_state(
            story_seed=story_seed,
            scene_count=scene_count,
            style_bible=active_style_bible,
        )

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
        tab_project,
        tab_export,
        tab_platform,
        tab_readiness,
        tab_archive,
        tab_manifest,
    ) = st.tabs(
        [
            "Overview",
            "Character Pressure",
            "POV Shift Map",
            "Scene Cards",
            "Style Bible",
            "Run History",
            "Project Profiles",
            "Proof Export",
            "Platform Package",
            "Readiness",
            "Archive",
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




    with tab_project:
        st.markdown("### Project Profiles")
        st.write("Create reusable project identities with their own story seed and style bible.")

        with st.form("create_project_profile"):
            new_name = st.text_input("Project name", value="New Consequence Story")
            new_logline = st.text_area(
                "Logline",
                value="A dynamic story where consequence determines who the audience follows.",
            )
            new_story_seed = st.text_area(
                "Default story seed",
                value=DEFAULT_STORY_SEED,
            )
            new_scene_count = st.slider("Default scene count", min_value=1, max_value=12, value=5)
            submitted = st.form_submit_button("Save Project Profile")

        if submitted:
            try:
                profile = create_project_profile(
                    name=new_name,
                    logline=new_logline,
                    story_seed=new_story_seed,
                    style_bible=style_bible,
                    default_scene_count=new_scene_count,
                )
                st.success(f"Saved project profile: {profile.name}")
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to save project profile: {exc}")

        st.markdown("### Editable Style Bible JSON")
        style_payload = st.text_area(
            "Current style bible",
            value=json.dumps(style_bible.to_dict(), indent=2),
            height=400,
        )

        if st.button("Save Style Bible Changes"):
            try:
                payload = json.loads(style_payload)
                updated_style = default_style_bible().__class__(
                    title=payload["title"],
                    genre_blend=payload["genre_blend"],
                    tone=payload["tone"],
                    visual_style=payload["visual_style"],
                    camera_language=payload["camera_language"],
                    lighting=payload["lighting"],
                    color_palette=list(payload.get("color_palette", [])),
                    pacing_rules=list(payload.get("pacing_rules", [])),
                    dialogue_rules=list(payload.get("dialogue_rules", [])),
                    sound_design=payload["sound_design"],
                    negative_style_rules=list(payload.get("negative_style_rules", [])),
                )
                save_style_bible(selected_profile.style_bible_id, updated_style)
                st.success("Style bible saved. Generate a new run to apply changes.")
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to save style bible: {exc}")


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



    with tab_platform:
        st.markdown("### Platform Package Export")
        st.write(
            "Create a distribution-ready package with title variants, description, tags, "
            "thumbnail plan, shorts cut plan, and publish checklist."
        )

        platform_name = st.text_input("Platform", value="YouTube")

        if st.button("Export Platform Package"):
            try:
                package = export_platform_package(manifest_path, platform=platform_name)
                st.success(f"Platform package exported to: `{package.output_dir}`")
                st.json(package.to_dict())
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to export platform package: {exc}")


        st.markdown("### Thumbnail Cover")
        st.write("Generate a 1280×720 PNG cover from the platform thumbnail plan.")

        if st.button("Generate Thumbnail Cover From Current Platform Package"):
            try:
                package = export_platform_package(manifest_path, platform=platform_name)
                thumbnail_plan = package.output_dir / "thumbnail_plan.json"
                thumbnail = export_thumbnail_from_plan(thumbnail_plan)
                st.success(f"Thumbnail exported to: `{thumbnail.output_path}`")
                st.image(str(thumbnail.output_path), caption="Generated thumbnail cover")
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to generate thumbnail: {exc}")



    with tab_readiness:
        st.markdown("### Readiness Scoring")
        st.write(
            "Score the current run for pitch readiness across POV clarity, scene completeness, "
            "dialogue, shot prompts, style bible, platform files, and thumbnail assets."
        )

        manifest_report = score_manifest_readiness(manifest_path)
        st.metric("Manifest readiness", f"{manifest_report.percent:.2f}%", manifest_report.grade)
        st.json(manifest_report.to_dict())

        if st.button("Export Readiness Report"):
            try:
                report_path = write_readiness_report(
                    manifest_report,
                    Path(manifest_path).with_name("readiness_report.json"),
                )
                st.success(f"Readiness report exported to: `{report_path}`")
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to export readiness report: {exc}")

        st.markdown("### Platform Package Readiness")
        if st.button("Score Current Platform Package"):
            try:
                package = export_platform_package(manifest_path, platform="YouTube")
                platform_report = score_platform_package_readiness(
                    package.output_dir,
                    manifest_path=manifest_path,
                )
                st.metric(
                    "Platform readiness",
                    f"{platform_report.percent:.2f}%",
                    platform_report.grade,
                )
                st.json(platform_report.to_dict())
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to score platform package: {exc}")



    with tab_archive:
        st.markdown("### ZIP Archive Export")
        st.write("Create a shareable ZIP from the current proof package or platform package.")

        if st.button("Export Proof Package ZIP"):
            try:
                package = export_proof_package(manifest_path)
                archive = export_directory_zip(package.output_dir)
                st.success(f"Proof ZIP exported to: `{archive.archive_path}`")
                st.json(archive.to_dict())
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to export proof ZIP: {exc}")

        if st.button("Export Platform Package ZIP"):
            try:
                package = export_platform_package(manifest_path, platform="YouTube")
                archive = export_directory_zip(package.output_dir)
                st.success(f"Platform ZIP exported to: `{archive.archive_path}`")
                st.json(archive.to_dict())
            except Exception as exc:  # pragma: no cover - UI guard
                st.error(f"Failed to export platform ZIP: {exc}")


    with tab_manifest:
        st.markdown("### Manifest Viewer")
        path = Path(manifest_path)
        if path.exists():
            st.json(json.loads(path.read_text(encoding="utf-8")))
        else:
            st.warning("Manifest file not found on disk.")


if __name__ == "__main__":
    render_app()

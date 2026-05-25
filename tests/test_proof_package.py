from __future__ import annotations

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.proof_package import export_proof_package
from core.style_bible import default_style_bible


def test_export_proof_package_creates_shareable_files(tmp_path):
    engine = NarrativeEngine()
    style = default_style_bible()

    run = engine.generate_run("A package export proof story.", scene_count=4)
    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)

    manifest_path = export_manifest(
        run,
        output_dir=str(tmp_path / "manifests"),
        style_bible=style,
    )

    package = export_proof_package(
        manifest_path,
        output_root=tmp_path / "proof_packages",
    )

    expected_files = {
        "story_brief.md",
        "pov_shift_map.md",
        "scene_cards.md",
        "dialogue_sheet.md",
        "shot_prompt_sheet.md",
        "style_bible.md",
        "manifest.json",
        "index.md",
    }

    assert package.run_id == run.id
    assert package.output_dir.exists()
    assert {path.name for path in package.files} == expected_files

    for path in package.files:
        assert path.exists()
        assert path.read_text(encoding="utf-8").strip()


def test_proof_package_index_links_all_package_files(tmp_path):
    engine = NarrativeEngine()
    style = default_style_bible()

    run = engine.generate_run("A package index proof story.", scene_count=2)
    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)

    manifest_path = export_manifest(
        run,
        output_dir=str(tmp_path / "manifests"),
        style_bible=style,
    )

    package = export_proof_package(
        manifest_path,
        output_root=tmp_path / "proof_packages",
    )

    index_path = package.output_dir / "index.md"
    index_text = index_path.read_text(encoding="utf-8")

    assert "Proof Package Index" in index_text
    assert "story_brief.md" in index_text
    assert "pov_shift_map.md" in index_text
    assert "dialogue_sheet.md" in index_text
    assert "shot_prompt_sheet.md" in index_text
    assert "style_bible.md" in index_text
    assert "manifest.json" in index_text

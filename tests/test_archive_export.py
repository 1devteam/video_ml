from __future__ import annotations

from pathlib import Path

from agents.dialogue import enrich_run_dialogue
from agents.shot_prompt import enrich_run_shot_prompts
from core.archive_export import export_directory_zip, list_archive_members
from core.manifest import export_manifest
from core.narrative_engine import NarrativeEngine
from core.platform_package import export_platform_package
from core.proof_package import export_proof_package
from core.style_bible import default_style_bible


def _manifest_path(tmp_path: Path):
    engine = NarrativeEngine()
    style = default_style_bible()
    run = engine.generate_run("Archive export proof story.", scene_count=3)

    enrich_run_dialogue(run, style)
    enrich_run_shot_prompts(run, style)

    return export_manifest(
        run,
        output_dir=str(tmp_path / "manifests"),
        style_bible=style,
    )


def test_export_directory_zip_archives_plain_directory(tmp_path):
    source = tmp_path / "package"
    source.mkdir()
    (source / "index.md").write_text("# Package\n", encoding="utf-8")
    (source / "data.json").write_text('{"ok": true}\n', encoding="utf-8")

    archive = export_directory_zip(source)
    members = list_archive_members(archive.archive_path)

    assert archive.file_count == 2
    assert archive.archive_path.exists()
    assert members == ["data.json", "index.md"]


def test_export_proof_package_zip_contains_expected_files(tmp_path):
    manifest_path = _manifest_path(tmp_path)
    package = export_proof_package(manifest_path, output_root=tmp_path / "proof_packages")

    archive = export_directory_zip(package.output_dir)
    members = set(list_archive_members(archive.archive_path))

    assert archive.file_count == len(package.files)
    assert "index.md" in members
    assert "story_brief.md" in members
    assert "manifest.json" in members


def test_export_platform_package_zip_contains_thumbnail_and_index(tmp_path):
    manifest_path = _manifest_path(tmp_path)
    package = export_platform_package(
        manifest_path,
        platform="YouTube",
        output_root=tmp_path / "platform_packages",
    )

    archive = export_directory_zip(package.output_dir)
    members = set(list_archive_members(archive.archive_path))

    assert "index.md" in members
    assert "thumbnail_cover.png" in members
    assert "platform_package.json" in members

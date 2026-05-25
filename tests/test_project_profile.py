from __future__ import annotations

from core.project_profile import (
    ProjectProfile,
    create_project_profile,
    default_project_profile,
    ensure_default_project_profile,
    list_project_profiles,
    load_project_profile,
    load_style_bible,
    save_project_profile,
    save_style_bible,
    slugify,
)
from core.style_bible import default_style_bible


def test_slugify_creates_safe_ids():
    assert slugify("My Big Show!!!") == "my-big-show"
    assert slugify("   ") == "untitled-project"


def test_project_profile_save_load_round_trip(tmp_path):
    profile = ProjectProfile(
        id="test-project",
        name="Test Project",
        logline="A test project.",
        story_seed="A test seed.",
        style_bible_id="test-style",
        default_scene_count=4,
    )

    save_project_profile(profile, directory=tmp_path)
    loaded = load_project_profile("test-project", directory=tmp_path)

    assert loaded == profile


def test_style_bible_save_load_round_trip(tmp_path):
    style = default_style_bible()

    save_style_bible("test-style", style, directory=tmp_path)
    loaded = load_style_bible("test-style", directory=tmp_path)

    assert loaded == style


def test_create_project_profile_saves_profile_and_style(tmp_path, monkeypatch):
    import core.project_profile as project_profile

    monkeypatch.setattr(project_profile, "PROJECT_PROFILES_DIR", tmp_path / "profiles")
    monkeypatch.setattr(project_profile, "STYLE_BIBLES_DIR", tmp_path / "styles")

    profile = create_project_profile(
        name="Proof Show",
        logline="A proof logline.",
        story_seed="A proof seed.",
        default_scene_count=6,
    )

    assert profile.id == "proof-show"
    assert profile.default_scene_count == 6
    assert load_project_profile("proof-show", directory=tmp_path / "profiles") == profile
    assert load_style_bible("proof-show", directory=tmp_path / "styles").title


def test_ensure_default_project_profile_creates_defaults(tmp_path, monkeypatch):
    import core.project_profile as project_profile

    monkeypatch.setattr(project_profile, "PROJECT_PROFILES_DIR", tmp_path / "profiles")
    monkeypatch.setattr(project_profile, "STYLE_BIBLES_DIR", tmp_path / "styles")

    profile = ensure_default_project_profile()
    profiles = list_project_profiles(directory=tmp_path / "profiles")

    assert profile == default_project_profile()
    assert profiles == [profile]
    assert load_style_bible(profile.style_bible_id, directory=tmp_path / "styles").title

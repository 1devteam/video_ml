from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.style_bible import StyleBible, default_style_bible


PROJECT_PROFILES_DIR = Path("data/projects/profiles")
STYLE_BIBLES_DIR = Path("data/style_bibles")


@dataclass(frozen=True)
class ProjectProfile:
    id: str
    name: str
    logline: str
    story_seed: str
    style_bible_id: str
    default_scene_count: int = 5

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "logline": self.logline,
            "story_seed": self.story_seed,
            "style_bible_id": self.style_bible_id,
            "default_scene_count": self.default_scene_count,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> ProjectProfile:
        required = ["id", "name", "logline", "story_seed", "style_bible_id"]
        missing = [key for key in required if not payload.get(key)]
        if missing:
            raise ValueError(f"Invalid project profile: missing {', '.join(missing)}")

        return cls(
            id=str(payload["id"]),
            name=str(payload["name"]),
            logline=str(payload["logline"]),
            story_seed=str(payload["story_seed"]),
            style_bible_id=str(payload["style_bible_id"]),
            default_scene_count=int(payload.get("default_scene_count", 5)),
        )


def slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return normalized or "untitled-project"


def default_project_profile() -> ProjectProfile:
    return ProjectProfile(
        id="consequence-flow-proof",
        name="Consequence Flow Proof",
        logline=(
            "A proof-of-concept story where perspective moves to whoever carries "
            "the strongest unresolved consequence."
        ),
        story_seed=(
            "A shop owner picks up a sealed drive after a courier falls, and the story "
            "follows whoever carries the strongest consequence."
        ),
        style_bible_id="consequence-flow-proof",
        default_scene_count=5,
    )


def save_project_profile(
    profile: ProjectProfile,
    directory: str | Path | None = None,
) -> Path:
    path = Path(directory) if directory is not None else PROJECT_PROFILES_DIR
    path.mkdir(parents=True, exist_ok=True)

    target = path / f"{profile.id}.json"
    target.write_text(json.dumps(profile.to_dict(), indent=2), encoding="utf-8")
    return target


def load_project_profile(
    profile_id: str,
    directory: str | Path | None = None,
) -> ProjectProfile:
    base_dir = Path(directory) if directory is not None else PROJECT_PROFILES_DIR
    path = base_dir / f"{profile_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Project profile not found: {path}")

    return ProjectProfile.from_dict(json.loads(path.read_text(encoding="utf-8")))


def list_project_profiles(
    directory: str | Path | None = None,
) -> list[ProjectProfile]:
    path = Path(directory) if directory is not None else PROJECT_PROFILES_DIR
    if not path.exists():
        return []

    profiles = [
        ProjectProfile.from_dict(json.loads(item.read_text(encoding="utf-8")))
        for item in sorted(path.glob("*.json"))
    ]
    return sorted(profiles, key=lambda item: item.name.lower())


def ensure_default_project_profile() -> ProjectProfile:
    profile = default_project_profile()
    style = default_style_bible()

    if not (PROJECT_PROFILES_DIR / f"{profile.id}.json").exists():
        save_project_profile(profile)

    if not (STYLE_BIBLES_DIR / f"{profile.style_bible_id}.json").exists():
        save_style_bible(profile.style_bible_id, style)

    return profile


def save_style_bible(
    style_bible_id: str,
    style_bible: StyleBible,
    directory: str | Path | None = None,
) -> Path:
    path = Path(directory) if directory is not None else STYLE_BIBLES_DIR
    path.mkdir(parents=True, exist_ok=True)

    target = path / f"{style_bible_id}.json"
    target.write_text(json.dumps(style_bible.to_dict(), indent=2), encoding="utf-8")
    return target


def load_style_bible(
    style_bible_id: str,
    directory: str | Path | None = None,
) -> StyleBible:
    base_dir = Path(directory) if directory is not None else STYLE_BIBLES_DIR
    path = base_dir / f"{style_bible_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Style bible not found: {path}")

    payload = json.loads(path.read_text(encoding="utf-8"))
    return style_bible_from_dict(payload)


def list_style_bibles(directory: str | Path | None = None) -> list[str]:
    path = Path(directory) if directory is not None else STYLE_BIBLES_DIR
    if not path.exists():
        return []

    return sorted(item.stem for item in path.glob("*.json"))


def style_bible_from_dict(payload: dict[str, Any]) -> StyleBible:
    return StyleBible(
        title=str(payload["title"]),
        genre_blend=str(payload["genre_blend"]),
        tone=str(payload["tone"]),
        visual_style=str(payload["visual_style"]),
        camera_language=str(payload["camera_language"]),
        lighting=str(payload["lighting"]),
        color_palette=[str(item) for item in payload.get("color_palette", [])],
        pacing_rules=[str(item) for item in payload.get("pacing_rules", [])],
        dialogue_rules=[str(item) for item in payload.get("dialogue_rules", [])],
        sound_design=str(payload["sound_design"]),
        negative_style_rules=[
            str(item) for item in payload.get("negative_style_rules", [])
        ],
    )


def create_project_profile(
    name: str,
    logline: str,
    story_seed: str,
    style_bible: StyleBible | None = None,
    default_scene_count: int = 5,
) -> ProjectProfile:
    profile_id = slugify(name)
    style_bible_id = profile_id

    profile = ProjectProfile(
        id=profile_id,
        name=name.strip(),
        logline=logline.strip(),
        story_seed=story_seed.strip(),
        style_bible_id=style_bible_id,
        default_scene_count=default_scene_count,
    )

    save_project_profile(profile)
    save_style_bible(style_bible_id, style_bible or default_style_bible())

    return profile

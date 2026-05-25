from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class StyleBible:
    title: str
    genre_blend: str
    tone: str
    visual_style: str
    camera_language: str
    lighting: str
    color_palette: list[str]
    pacing_rules: list[str]
    dialogue_rules: list[str]
    sound_design: str
    negative_style_rules: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "genre_blend": self.genre_blend,
            "tone": self.tone,
            "visual_style": self.visual_style,
            "camera_language": self.camera_language,
            "lighting": self.lighting,
            "color_palette": list(self.color_palette),
            "pacing_rules": list(self.pacing_rules),
            "dialogue_rules": list(self.dialogue_rules),
            "sound_design": self.sound_design,
            "negative_style_rules": list(self.negative_style_rules),
        }


def default_style_bible() -> StyleBible:
    return StyleBible(
        title="Consequence Flow Proof",
        genre_blend="grounded suspense, emotional thriller, AI-native drama",
        tone="tense, intimate, urgent, consequence-driven",
        visual_style=(
            "realistic cinematic look with grounded environments, expressive close-ups, "
            "and clear spatial continuity"
        ),
        camera_language=(
            "handheld when control is slipping, locked-off frames when hidden systems are watching, "
            "close tracking shots during POV transfer"
        ),
        lighting="low-key practical lighting, soft shadows, motivated contrast",
        color_palette=["steel blue", "warm amber practicals", "deep shadow", "muted gray"],
        pacing_rules=[
            "cut on pressure, not decoration",
            "never reset emotional tension after a POV shift",
            "use overlapping sound to bridge perspective transfers",
            "keep shots readable before becoming stylish",
        ],
        dialogue_rules=[
            "short lines under pressure",
            "each line must reveal emotion, conflict, or knowledge gap",
            "avoid exposition unless a character is weaponizing information",
            "let silence carry consequence when stronger than speech",
        ],
        sound_design=(
            "low room tone, distant motion, breath, footsteps, subtle rising pressure, "
            "audio bridges across POV shifts"
        ),
        negative_style_rules=[
            "no random jump cuts",
            "no cheerful lighting during active threat",
            "no sitcom tone",
            "no exposition dumps",
            "no disconnected visual prompts",
        ],
    )

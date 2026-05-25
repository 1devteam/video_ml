from __future__ import annotations

import json
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


THUMBNAIL_SIZE = (1280, 720)
BACKGROUND_COLOR = (18, 18, 24)
PANEL_COLOR = (30, 30, 42)
PRIMARY_TEXT_COLOR = (255, 238, 120)
SECONDARY_TEXT_COLOR = (245, 245, 245)
ACCENT_COLOR = (255, 70, 70)
MUTED_TEXT_COLOR = (180, 180, 190)


@dataclass(frozen=True)
class ThumbnailExport:
    output_path: Path
    plan_path: Path
    width: int
    height: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "output_path": str(self.output_path),
            "plan_path": str(self.plan_path),
            "width": self.width,
            "height": self.height,
        }


def export_thumbnail_from_plan(
    thumbnail_plan_path: str | Path,
    output_path: str | Path | None = None,
) -> ThumbnailExport:
    plan_path = Path(thumbnail_plan_path)
    if not plan_path.exists():
        raise FileNotFoundError(f"Thumbnail plan not found: {plan_path}")

    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    target = (
        Path(output_path)
        if output_path is not None
        else plan_path.with_name("thumbnail_cover.png")
    )
    target.parent.mkdir(parents=True, exist_ok=True)

    image = render_thumbnail(plan)
    image.save(target)

    return ThumbnailExport(
        output_path=target,
        plan_path=plan_path,
        width=image.width,
        height=image.height,
    )


def render_thumbnail(plan: dict[str, Any]) -> Image.Image:
    image = Image.new("RGB", THUMBNAIL_SIZE, color=BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)

    title_font = _load_font(size=68, bold=True)
    secondary_font = _load_font(size=42, bold=True)
    small_font = _load_font(size=26, bold=False)

    primary_text = str(plan.get("primary_text") or "Dynamic Story Engine")
    secondary_text = str(plan.get("secondary_text") or "NO FIXED MAIN CHARACTER")
    visual_focus = str(plan.get("visual_focus") or "consequence-driven POV shift")
    mood = str(plan.get("mood") or "cinematic suspense")

    _draw_background_panels(draw)
    _draw_consequence_nodes(draw)

    draw.rectangle([(70, 68), (560, 88)], fill=ACCENT_COLOR)

    y = 120
    for line in _wrap_text(primary_text, width=24, max_lines=3):
        draw.text((70, y), line, fill=PRIMARY_TEXT_COLOR, font=title_font)
        y += 78

    draw.text((72, y + 18), secondary_text, fill=SECONDARY_TEXT_COLOR, font=secondary_font)

    draw.text((72, 610), "VIDEO_ML PROOF PACKAGE", fill=MUTED_TEXT_COLOR, font=small_font)
    draw.text((72, 645), mood.upper()[:80], fill=MUTED_TEXT_COLOR, font=small_font)

    _draw_visual_focus(draw, visual_focus, small_font)

    return image


def _draw_background_panels(draw: ImageDraw.ImageDraw) -> None:
    draw.rounded_rectangle([(40, 40), (1240, 680)], radius=38, outline=(60, 60, 75), width=4)
    draw.rounded_rectangle([(690, 95), (1165, 590)], radius=28, fill=PANEL_COLOR, outline=(70, 70, 90), width=3)


def _draw_consequence_nodes(draw: ImageDraw.ImageDraw) -> None:
    nodes = [(760, 220), (930, 350), (1080, 220)]
    labels = ["POV 1", "CONSEQUENCE", "POV 2"]

    for start, end in [(nodes[0], nodes[1]), (nodes[1], nodes[2])]:
        draw.line([start, end], fill=ACCENT_COLOR, width=8)

    colors = [(80, 120, 220), ACCENT_COLOR, (240, 180, 70)]
    for (x, y), label, color in zip(nodes, labels, colors, strict=True):
        draw.ellipse([(x - 58, y - 58), (x + 58, y + 58)], fill=color, outline=(255, 255, 255), width=4)
        draw.text((x - 42, y + 75), label, fill=SECONDARY_TEXT_COLOR, font=_load_font(size=24, bold=True))


def _draw_visual_focus(draw: ImageDraw.ImageDraw, visual_focus: str, font: ImageFont.ImageFont) -> None:
    y = 475
    draw.text((725, y), "VISUAL PLAN", fill=PRIMARY_TEXT_COLOR, font=_load_font(size=28, bold=True))
    y += 42

    for line in _wrap_text(visual_focus, width=34, max_lines=3):
        draw.text((725, y), line, fill=SECONDARY_TEXT_COLOR, font=font)
        y += 32


def _wrap_text(text: str, width: int, max_lines: int) -> list[str]:
    lines = textwrap.wrap(text, width=width)
    if not lines:
        return [""]

    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(". ") + "..."

    return lines


def _load_font(size: int, bold: bool) -> ImageFont.ImageFont:
    candidates = (
        ["DejaVuSans-Bold.ttf", "Arial Bold.ttf"] if bold else ["DejaVuSans.ttf", "Arial.ttf"]
    )

    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue

    return ImageFont.load_default()

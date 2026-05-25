from __future__ import annotations

import json

from PIL import Image

from core.thumbnail import THUMBNAIL_SIZE, export_thumbnail_from_plan, render_thumbnail


def test_render_thumbnail_creates_expected_image_size():
    image = render_thumbnail(
        {
            "primary_text": "What If The Main Character Could Change?",
            "secondary_text": "NO FIXED MAIN CHARACTER",
            "visual_focus": "three characters separated by consequence lines",
            "mood": "cinematic suspense",
        }
    )

    assert image.size == THUMBNAIL_SIZE


def test_export_thumbnail_from_plan_writes_png(tmp_path):
    plan_path = tmp_path / "thumbnail_plan.json"
    output_path = tmp_path / "thumbnail_cover.png"

    plan_path.write_text(
        json.dumps(
            {
                "primary_text": "What If The Main Character Could Change?",
                "secondary_text": "NO FIXED MAIN CHARACTER",
                "visual_focus": "three characters separated by consequence lines",
                "mood": "cinematic suspense",
            }
        ),
        encoding="utf-8",
    )

    export = export_thumbnail_from_plan(plan_path, output_path=output_path)

    assert export.output_path == output_path
    assert export.plan_path == plan_path
    assert export.width == 1280
    assert export.height == 720
    assert output_path.exists()

    image = Image.open(output_path)
    assert image.size == THUMBNAIL_SIZE

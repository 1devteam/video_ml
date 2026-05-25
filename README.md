# VIDEO_ML Dynamic Narrative Engine

`video_ml` is an AI-native narrative pipeline for creating stories where perspective shifts according to consequence, emotion, and tension.

## Current Phase

Phase 7: LLM adapter boundary and offline mock generation mode.

## Core Contract

Input:

```text
story_seed
scene_count
project_profile
style_bible


## Readiness Scoring

Phase 10 adds a readiness scoring loop for manifests and platform packages.

The readiness report scores:

- scene completeness
- POV shift clarity
- dialogue completeness
- shot prompt completeness
- style bible presence
- consequence continuity
- platform package file completeness
- title variants
- thumbnail presence
- shorts cut plan
- publish checklist

Grades:

- `pitch-ready`
- `needs-review`
- `rough-proof`
- `not-ready`


## ZIP Archive Export

Phase 11 adds shareable ZIP archive export.

Any generated proof package or platform package directory can be compressed into a `.zip` file for transfer, review, pitching, or storage.

The archive exporter preserves package-relative paths and avoids committing generated archives to git.

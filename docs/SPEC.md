# VIDEO_ML Dynamic Narrative Engine — Production Spec Sheet

## 1. Product Identity

**Project name:** `video_ml`

**Working product title:** Dynamic Narrative Engine

**Core concept:** A production system for creating AI-assisted stories where the narrative focus shifts between characters according to story pressure, emotional consequence, and audience engagement logic.

**Primary proof:** A story can move between people without breaking engagement.

**Long-term vision:** Build an AI-native film and episodic content studio that generates, manages, previews, and exports dynamic narrative sequences with POV transfer, emotional continuity, shot planning, dialogue, style control, and production manifests.

---

## 2. Current Base Assessment

The current repository is a clean Python event-bus pipeline with these core pieces:

```text
video_ml/
├── orchestrator.py
├── agents/
│   ├── caption.py
│   ├── segment.py
│   └── style.py
├── utils/
│   ├── bus.py
│   └── logger.py
├── data/assets/
└── docs/snapshots/

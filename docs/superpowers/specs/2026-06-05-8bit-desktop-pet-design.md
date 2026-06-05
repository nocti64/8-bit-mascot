# 8-bit Desktop Pet — Design Spec

**Date:** 2026-06-05  
**Stack:** Python + PyQt6  
**Status:** Approved

---

## Overview

A Windows 11 desktop pet app featuring two 8-bit pixel art characters — the user and their wife — rendered from real photos using AI generation. Characters float on the desktop in transparent windows, animate independently, and react to clicks.

---

## Art Pipeline

### Tool
ChatGPT (DALL-E 4) with photo reference upload. Fallback: Midjourney `--cref` for cross-image character consistency.

### Sprite Format
- Resolution: 64×64 px per frame
- Style: 8-bit retro, solid outline, transparent background (PNG)
- Layout: all frames for one animation in a single horizontal sprite sheet PNG

### Animation States (MVP)

| State | Frames | Notes |
|---|---|---|
| idle | 2 | gentle breathing loop |
| walk_right | 4 | horizontal walk cycle |
| walk_left | 4 | horizontally flipped walk_right (no separate sprite needed) |
| jump | 3 | up / peak / land |
| happy | 4 | bounce/spin loop |
| look_right | 2 | head turn |
| look_left | 2 | head turn |

### Generation Order
1. Generate `idle` for character A → confirm likeness
2. Use idle as reference → generate remaining 6 animations for character A
3. Repeat for character B (wife)

---

## App Architecture

```
8-bit-mascot/
├── main.py              # entry point — spawns two Character windows
├── character.py         # Character class: state machine + animation loop
├── sprite_sheet.py      # loads PNG, slices into frame list
├── config.py            # per-character config (paths, speed, scale)
└── assets/
    ├── nocti/           # user's sprite sheets
    │   ├── idle.png
    │   ├── walk_right.png   # walk_left is this flipped in code
    │   ├── jump.png
    │   ├── happy.png
    │   ├── look_right.png
    │   └── look_left.png
    └── wife/            # wife's sprite sheets (same structure)
```

---

## Behavior State Machine

```
idle ──(random 3–8s timer)──▶ walk_right / walk_left
  ▲                                    │
  └──────────(reached screen edge)─────┘
  ▲
  └──(random 3–8s)──▶ look_left / look_right / happy / jump
                              │
                         (animation done)──▶ idle

click on character ──▶ happy (then back to idle)
```

Rules:
- Each character runs its own independent state machine
- Screen boundary detection: reverse direction when hitting left/right edge
- Characters stay above the taskbar (bottom boundary = screen height - taskbar height)
- No character-to-character interaction in MVP

---

## Animation Engine

- `QTimer` fires every 120ms (~8 FPS) — appropriate for pixel art feel
- `sprite_sheet.py` slices a horizontal PNG into a list of `QPixmap` frames
- `character.py` cycles through frames; on last frame, signals state machine to advance
- Window: `Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool`, transparent background

---

## Config Schema (`config.py`)

```python
CHARACTERS = {
    "nocti": {
        "sprite_dir": "assets/nocti",
        "speed": 2,          # px per tick
        "scale": 2,          # render at 2× (128×128 on screen)
        "start_x": 200,
        "start_y": None,     # None = bottom of screen
    },
    "wife": {
        "sprite_dir": "assets/wife",
        "speed": 2,
        "scale": 2,
        "start_x": 400,
        "start_y": None,
    },
}
```

---

## MVP Scope

**In scope:**
- Two independent characters on desktop
- 7 animation states per character
- Click-to-happy interaction
- Random idle behavior loop
- Always-on-top transparent windows

**Out of scope (future phases):**
- Character-to-character interaction / dialogue
- Mood/hunger system
- Weather or time-of-day reactions
- System tray controls
- Birthday / special events

---

## Packaging

- Development: `python main.py`
- Distribution: PyInstaller → single `.exe`
  ```
  pyinstaller --onefile --windowed --add-data "assets;assets" main.py
  ```


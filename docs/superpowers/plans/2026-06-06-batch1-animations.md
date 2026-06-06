# Batch 1 Animations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add 5 new animation states (walk_left as dedicated sprite, sit_down, sit_idle, stand_up, wave, eat_fries) to character.py, with correct state-transition logic and updated behavior picker.

**Architecture:** All changes are isolated to `character.py` (SPRITE_FILES constant, `_load_sprites`, `_tick`, `_pick_behavior`) and `scripts/make_placeholders.py` (placeholder generation). A new module-level `_STATE_TRANSITIONS` dict drives sit/stand sequencing; `_STANDING_BEHAVIORS` drives the random picker. Tests live in `tests/test_character.py`.

**Tech Stack:** Python 3, PyQt6, pytest-qt, Pillow (for placeholder generation)

---

## File Map

| File | Change |
|---|---|
| `scripts/make_placeholders.py` | Add new sprite entries to `SPRITE_FILES` |
| `character.py` | Update `SPRITE_FILES`, `_load_sprites`, `_tick`, `_pick_behavior`; add `_STATE_TRANSITIONS`, `_STANDING_BEHAVIORS`, `_STANDING_WEIGHTS` |
| `tests/test_character.py` | Add tests for new sprites, transitions, behavior picker |

---

## Task 1: Extend make_placeholders.py with new sprites

**Files:**
- Modify: `scripts/make_placeholders.py`

- [ ] **Step 1: Update SPRITE_FILES in make_placeholders.py**

Replace the existing `SPRITE_FILES` dict (lines 5–12) with:

```python
SPRITE_FILES = {
    "idle": 2,
    "walk_right": 4,
    "walk_left": 4,
    "jump": 3,
    "happy": 4,
    "look_right": 2,
    "look_left": 2,
    "sit_down": 3,
    "sit_idle": 2,
    "stand_up": 3,
    "wave": 3,
    "eat_fries": 4,
}
```

- [ ] **Step 2: Regenerate placeholder sprites**

Run from the project root (`D:\8-bit-mascot`):

```bash
python scripts/make_placeholders.py
```

Expected output:
```
Generated tim sprites → assets/tim/
Generated melody sprites → assets/melody/
```

Verify the new files exist:
```bash
python -c "from pathlib import Path; print([p.name for p in Path('assets/tim').iterdir()])"
```

Expected: list includes `walk_left.png`, `sit_down.png`, `sit_idle.png`, `stand_up.png`, `wave.png`, `eat_fries.png`

- [ ] **Step 3: Commit**

```bash
git add scripts/make_placeholders.py assets/
git commit -m "feat: add placeholder sprites for batch 1 animations"
```

---

## Task 2: Add new sprites to character.py and load walk_left from file

**Files:**
- Modify: `character.py` (lines 8–15, 34–39)
- Test: `tests/test_character.py`

- [ ] **Step 1: Write the failing test**

The existing `test_walk_left_sprites_exist` already covers walk_left frame count — no new test needed for that. Add only the test for the 5 brand-new states:

Add to `tests/test_character.py`:

```python
def test_new_sprites_loaded(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    expected = {"sit_down": 3, "sit_idle": 2, "stand_up": 3, "wave": 3, "eat_fries": 4}
    for state, count in expected.items():
        assert state in char.sprites, f"missing sprite: {state}"
        assert len(char.sprites[state]) == count, f"{state}: expected {count} frames"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_character.py::test_new_sprites_loaded -v
```

Expected: FAIL with `AssertionError: missing sprite: sit_down` — the states aren't in SPRITE_FILES yet.

- [ ] **Step 3: Update SPRITE_FILES constant in character.py**

Replace lines 8–15 in `character.py`:

```python
SPRITE_FILES = {
    "idle": 2,
    "walk_right": 4,
    "walk_left": 4,
    "jump": 3,
    "happy": 4,
    "look_right": 2,
    "look_left": 2,
    "sit_down": 3,
    "sit_idle": 2,
    "stand_up": 3,
    "wave": 3,
    "eat_fries": 4,
}
```

- [ ] **Step 4: Remove the flip_horizontal line from _load_sprites**

Replace the full `_load_sprites` method (lines 34–39) with:

```python
def _load_sprites(self):
    sprite_dir = Path(self.config.sprite_dir)
    self.sprites = {}
    for state, count in SPRITE_FILES.items():
        self.sprites[state] = load_frames(str(sprite_dir / f"{state}.png"), count)
```

The `flip_horizontal` import and call are no longer needed. Remove the `flip_horizontal` import from the `from sprite_sheet import` line at the top of the file too.

Updated import (line 6):
```python
from sprite_sheet import load_frames
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest tests/test_character.py -v
```

Expected: all PASS including the two new tests.

- [ ] **Step 6: Commit**

```bash
git add character.py tests/test_character.py
git commit -m "feat: load walk_left and batch 1 sprites from file"
```

---

## Task 3: Add state transition logic for sit/stand sequence

**Files:**
- Modify: `character.py` (module level + `_tick`)
- Test: `tests/test_character.py`

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_character.py`:

```python
def test_sit_down_transitions_to_sit_idle(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_down")
    # Advance through all 3 sit_down frames (frame_index goes 0→1→2→0)
    for _ in range(3):
        char._tick()
    assert char.state == "sit_idle"


def test_sit_idle_loops(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_idle")
    # Advance through all 2 sit_idle frames
    for _ in range(2):
        char._tick()
    assert char.state == "sit_idle"


def test_stand_up_transitions_to_idle(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("stand_up")
    # Advance through all 3 stand_up frames
    for _ in range(3):
        char._tick()
    assert char.state == "idle"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_character.py::test_sit_down_transitions_to_sit_idle tests/test_character.py::test_sit_idle_loops tests/test_character.py::test_stand_up_transitions_to_idle -v
```

Expected: all FAIL — sit_down returns to idle instead of sit_idle.

- [ ] **Step 3: Add _STATE_TRANSITIONS constant and update _tick**

Add this constant at module level in `character.py`, directly below the `SPRITE_FILES` dict:

```python
_STATE_TRANSITIONS = {
    "sit_down": "sit_idle",
    "sit_idle": "sit_idle",
    "stand_up": "idle",
}
```

Replace the `_tick` method with:

```python
def _tick(self):
    frames = self.sprites[self.state]
    pixmap = frames[self.frame_index].scaled(
        self._size,
        self._size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.FastTransformation,
    )
    self.label.setPixmap(pixmap)
    self.frame_index = (self.frame_index + 1) % len(frames)

    if self.state in ("walk_right", "walk_left"):
        self._walk()
    elif self.frame_index == 0:
        self._set_state(_STATE_TRANSITIONS.get(self.state, "idle"))
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_character.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add character.py tests/test_character.py
git commit -m "feat: add sit/stand state transition logic"
```

---

## Task 4: Update behavior picker with new animations

**Files:**
- Modify: `character.py` (module level + `_pick_behavior`)
- Test: `tests/test_character.py`

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_character.py`:

```python
def test_pick_behavior_when_sitting_always_stands_up(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_idle")
    # Run picker 20 times — must always produce stand_up when sitting
    for _ in range(20):
        char._pick_behavior()
        assert char.state == "stand_up", "Expected stand_up while in sit_idle"
        char._set_state("sit_idle")  # reset back to sitting for next iteration


def test_pick_behavior_includes_new_standing_states(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("idle")
    seen = set()
    for _ in range(500):
        char._pick_behavior()
        seen.add(char.state)
        char._set_state("idle")
    assert "sit_down" in seen
    assert "wave" in seen
    assert "eat_fries" in seen
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_character.py::test_pick_behavior_when_sitting_always_stands_up tests/test_character.py::test_pick_behavior_includes_new_standing_states -v
```

Expected: first test FAILS (sit_idle doesn't route to stand_up), second FAILS (new states not in picker).

- [ ] **Step 3: Add behavior constants and update _pick_behavior**

Add these constants at module level in `character.py`, below `_STATE_TRANSITIONS`:

```python
_STANDING_BEHAVIORS = [
    "walk_right", "walk_left", "jump", "happy",
    "look_right", "look_left", "idle", "sit_down", "wave", "eat_fries",
]
_STANDING_WEIGHTS = [15, 15, 10, 10, 10, 10, 5, 10, 10, 5]
```

Replace the `_pick_behavior` method:

```python
def _pick_behavior(self):
    if self.state == "sit_idle":
        chosen = "stand_up"
    else:
        chosen = random.choices(_STANDING_BEHAVIORS, weights=_STANDING_WEIGHTS)[0]
    if chosen == "walk_right":
        self.direction = 1
    elif chosen == "walk_left":
        self.direction = -1
    self._set_state(chosen)
    self._schedule_next_behavior()
```

- [ ] **Step 4: Run the full test suite**

```bash
pytest tests/ -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add character.py tests/test_character.py
git commit -m "feat: update behavior picker for batch 1 animations"
```

# Pet Control Panel — Design Spec

**Date:** 2026-06-06
**Stack:** Python + PyQt6
**Status:** Approved

---

## Overview

A floating `QWidget` control panel that lists all active characters with individual Show/Hide toggle buttons and global Show All / Hide All controls. Opened from the system tray right-click menu. `PetController` owns it and calls `refresh()` whenever character visibility changes.

---

## Architecture

```
PetController
├── Character: Tim
├── Character: Melody
├── Character: 王老闆
├── QSystemTrayIcon    ← adds "Control Panel" menu item
└── ControlPanel       ← new, owned by PetController
```

### File Changes

| File | Change |
|---|---|
| `control_panel.py` | New — `ControlPanel(QWidget)` with character list and toggle buttons |
| `pet_controller.py` | Create `ControlPanel`, add "Control Panel" to tray menu, call `refresh()` after every show/hide |

---

## UI Layout

```
┌─────────────────────────┐
│  Pet Control Panel      │  ← standard title bar (draggable, closable)
├─────────────────────────┤
│  Tim        [  Show  ]  │  ← button label reflects current visibility
│  Melody     [  Hide  ]  │
│  王老闆     [  Show  ]  │
│  ...                    │  ← one row per character, auto-generated
├─────────────────────────┤
│  [Show All] [Hide All]  │
└─────────────────────────┘
```

---

## ControlPanel

```python
class ControlPanel(QWidget):
    show_requested = pyqtSignal(str)    # character name
    hide_requested = pyqtSignal(str)    # character name
    show_all_requested = pyqtSignal()
    hide_all_requested = pyqtSignal()
```

- Constructed with `character_names: list[str]` — builds one row per name
- `self._buttons: dict[str, QPushButton]` — keyed by character name
- `refresh(visible_names: set[str])` — updates button labels to match current visibility
- Window flags: `WindowStaysOnTopHint` — always on top
- Close button hides window (`closeEvent` calls `self.hide()`, does not quit app)
- Fixed width, height adjusts to number of characters

### Toggle Button Behavior

- Label shows `"Hide"` when character is currently visible
- Label shows `"Show"` when character is currently hidden
- Clicking emits `show_requested(name)` or `hide_requested(name)` depending on current state

---

## PetController Changes

1. Construct `ControlPanel` with all character names after characters are created
2. Connect `ControlPanel` signals to existing `_show_all`, `_hide_all`, `_on_hide`, and new `_on_show` methods
3. Add `"Control Panel"` action to tray menu → calls `self._control_panel.show()`
4. After every `show()` / `hide()` on any character, call `self._control_panel.refresh(visible_names)`

### New `_on_show` method

```python
def _on_show(self, name: str):
    self._characters[name].show()
    self._refresh_panel()
```

### `_refresh_panel` helper

```python
def _refresh_panel(self):
    visible = {name for name, c in self._characters.items() if c.isVisible()}
    self._control_panel.refresh(visible)
```

Called after every visibility change (show, hide, show_all, hide_all, toggle_peer).

---

## Tray Menu (updated)

```
┌─────────────────────┐
│  Control Panel      │  ← new item at top
├─────────────────────┤
│  Show All           │
│  Hide All           │
├─────────────────────┤
│  Quit               │
└─────────────────────┘
```

---

## Out of Scope

- Adding / removing characters at runtime
- Editing config values (speed, scale, etc.)
- Character preview thumbnails
- Per-character animation triggers from control panel

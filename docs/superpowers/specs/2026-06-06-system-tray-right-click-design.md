# System Tray + Right-Click Interaction — Design Spec

**Date:** 2026-06-06
**Stack:** Python + PyQt6
**Status:** Approved

---

## Overview

Add a `PetController` class that owns all characters and a system tray icon, acting as the central coordinator. Characters emit Qt signals for user interactions; the controller routes those to the appropriate action. Characters have no knowledge of each other — all cross-character logic lives in the controller.

---

## Architecture

```
main.py
  └── PetController(QObject)
        ├── QSystemTrayIcon   (global tray menu)
        ├── Character: Tim    (character window)
        └── Character: Melody (character window)
```

### File Changes

| File | Change |
|---|---|
| `pet_controller.py` | New — owns characters + tray icon, routes signals |
| `character.py` | Add `contextMenuEvent`, emit `hide_requested` + `action_requested` signals |
| `main.py` | Create `PetController`, pass characters to it |

---

## Character Signals

Two new `pyqtSignal`s on `Character`:

```python
hide_requested = pyqtSignal(str)        # payload: character name
action_requested = pyqtSignal(str, str) # payload: character name, state name
```

Characters do NOT reference each other. All cross-character logic is handled by `PetController`.

---

## Right-Click Context Menu (per character)

Triggered by `contextMenuEvent` on `Character`. All 7 animation states are available:

```
┌─────────────────────┐
│ [Character Name]    │  ← disabled title item
├─────────────────────┤
│  Pet (Happy)        │  → action_requested(name, "happy")
│  Jump               │  → action_requested(name, "jump")
│  Walk Right         │  → action_requested(name, "walk_right")
│  Walk Left          │  → action_requested(name, "walk_left")
│  Look Right         │  → action_requested(name, "look_right")
│  Look Left          │  → action_requested(name, "look_left")
│  Idle               │  → action_requested(name, "idle")
├─────────────────────┤
│  Hide [Name]        │  → hide_requested(name)
│  Show/Hide [Peer]   │  → action_requested(name, "toggle_peer:[peer_name]")
├─────────────────────┤
│  Quit               │  → QApplication.quit()
└─────────────────────┘
```

"Show/Hide [Peer]" label updates dynamically:
- "Show Melody" if Melody is hidden
- "Hide Melody" if Melody is visible

Characters with no peers omit the peer toggle item.

---

## System Tray Menu

Single `QSystemTrayIcon` in `PetController`. Right-clicking the tray icon shows:

```
┌─────────────────────┐
│  Show All           │  → show all characters
│  Hide All           │  → hide all characters
├─────────────────────┤
│  Quit               │  → QApplication.quit()
└─────────────────────┘
```

Tray icon: 16×16 solid blue square (same as Tim's placeholder color `#6495ED`). Replace with real sprite once AI art is ready.

Double-clicking the tray icon toggles Show All / Hide All.

---

## PetController

```python
class PetController(QObject):
    def __init__(self, characters: list[Character]):
        super().__init__()
        self._characters = {c.config.name: c for c in characters}
        for char in characters:
            char.hide_requested.connect(self._on_hide)
            char.action_requested.connect(self._on_action)
        self._tray = self._build_tray()

    def _on_hide(self, name: str):
        self._characters[name].hide()

    def _on_action(self, name: str, action: str):
        if action.startswith("toggle_peer:"):
            peer_name = action.split(":", 1)[1]
            peer = self._characters[peer_name]
            peer.hide() if peer.isVisible() else peer.show()
        else:
            self._characters[name]._set_state(action)

    def _show_all(self):
        for char in self._characters.values():
            char.show()

    def _hide_all(self):
        for char in self._characters.values():
            char.hide()
```

---

## Updated main.py

```python
def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    characters = [
        Character(load_config(str(p)))
        for p in sorted(Path("characters").glob("*.yaml"))
    ]
    controller = PetController(characters)
    for char in characters:
        char.show()
    sys.exit(app.exec())
```

---

## Peer Name Resolution

`Character` does not know its peers at construction time. The right-click menu needs to show/hide peer names. Two options for populating peer info:

- `PetController` calls `char.set_peers(peer_names: list[str])` after creating all characters
- `Character.contextMenuEvent` queries peers from controller via signal/callback

**Decision:** `PetController` calls `char.set_peers(peer_names)` after init. `Character` stores `self._peers: list[str]` and uses it when building the context menu. This keeps `Character` self-contained.

```python
# In Character:
def set_peers(self, peer_names: list[str]):
    self._peers = peer_names  # names of other characters
```

`_peers` defaults to `[]`. If empty, the "Show/Hide peer" section is omitted from the context menu.

---

## Behavior During Right-Click

- Right-click pauses the behavior timer for that character while the menu is open
- Menu closes → behavior timer resumes
- Left-click still triggers happy (existing behavior preserved)

---

## Out of Scope

- Tray icon showing real sprite (post-AI-art)
- Per-character tray icons
- "Summon here" (warp to cursor position)

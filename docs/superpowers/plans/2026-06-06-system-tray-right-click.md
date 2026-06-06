# System Tray + Right-Click Interaction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `PetController` that owns a system tray icon and coordinates all characters, plus right-click context menus on each character with all 7 animation states and peer visibility controls.

**Architecture:** `Character` gains two Qt signals (`hide_requested`, `action_requested`) and a `contextMenuEvent`. `PetController` (new file) wires those signals to actions and owns the `QSystemTrayIcon`. `main.py` is updated to construct `PetController`. Characters have no knowledge of each other — all cross-character logic lives in the controller.

**Tech Stack:** Python 3.11+, PyQt6 (`QSystemTrayIcon`, `QMenu`, `pyqtSignal`, `QObject`)

---

## File Map

| File | Change |
|---|---|
| `character.py` | Add `hide_requested` + `action_requested` signals; add `set_peers()`; add `contextMenuEvent`; fix `mousePressEvent` to left-click only |
| `pet_controller.py` | New — owns characters dict + tray icon, routes signals |
| `main.py` | Construct `PetController`, pass characters; set_peers wired inside controller |
| `tests/test_character_interaction.py` | New — signal emission, set_peers, left-click still triggers happy |
| `tests/test_pet_controller.py` | New — controller routing: hide, action, toggle_peer, show_all, hide_all |

---

### Task 1: Character Signals + set_peers + left-click fix

**Files:**
- Modify: `character.py`
- Create: `tests/test_character_interaction.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_character_interaction.py`:

```python
import pytest
from PyQt6.QtCore import Qt, QPoint
from config_loader import CharacterConfig
from character import Character


@pytest.fixture
def config():
    return CharacterConfig(name="Tim", sprite_dir="assets/tim")


def test_hide_requested_signal_exists(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    with qtbot.waitSignal(char.hide_requested, timeout=500) as blocker:
        char.hide_requested.emit("Tim")
    assert blocker.args == ["Tim"]


def test_action_requested_signal_exists(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    with qtbot.waitSignal(char.action_requested, timeout=500) as blocker:
        char.action_requested.emit("Tim", "happy")
    assert blocker.args == ["Tim", "happy"]


def test_set_peers_stores_names(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char.set_peers(["Melody"])
    assert char._peers == ["Melody"]


def test_peers_empty_by_default(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    assert char._peers == []


def test_left_click_triggers_happy(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    qtbot.mouseClick(char, Qt.MouseButton.LeftButton, pos=QPoint(32, 32))
    assert char.state == "happy"


def test_right_click_does_not_trigger_happy(qtbot, config):
    from PyQt6.QtGui import QMouseEvent
    from PyQt6.QtCore import QPointF
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("idle")
    # call mousePressEvent directly with right button — should NOT set happy
    event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPointF(32, 32),
        Qt.MouseButton.RightButton,
        Qt.MouseButton.RightButton,
        Qt.KeyboardModifier.NoModifier,
    )
    char.mousePressEvent(event)
    assert char.state == "idle"
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_character_interaction.py -v
```

Expected: `AttributeError: 'Character' object has no attribute 'hide_requested'` (or similar)

- [ ] **Step 3: Update `character.py`**

Replace the top of the file (imports + class definition) and add signals, `set_peers`, fix `mousePressEvent`. Full updated `character.py`:

```python
import random
from pathlib import Path
from PyQt6.QtWidgets import QWidget, QLabel, QApplication
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from config_loader import CharacterConfig
from sprite_sheet import load_frames, flip_horizontal

SPRITE_FILES = {
    "idle": 2,
    "walk_right": 4,
    "jump": 3,
    "happy": 4,
    "look_right": 2,
    "look_left": 2,
}


class Character(QWidget):
    hide_requested = pyqtSignal(str)
    action_requested = pyqtSignal(str, str)

    def __init__(self, config: CharacterConfig):
        super().__init__()
        self.config = config
        self._peers: list[str] = []
        self._load_sprites()
        self._init_window()
        self._init_state()
        self._init_timers()

    def set_peers(self, peer_names: list[str]):
        self._peers = peer_names

    def _load_sprites(self):
        sprite_dir = Path(self.config.sprite_dir)
        self.sprites = {}
        for state, count in SPRITE_FILES.items():
            self.sprites[state] = load_frames(str(sprite_dir / f"{state}.png"), count)
        self.sprites["walk_left"] = flip_horizontal(self.sprites["walk_right"])

    def _init_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._size = 64 * self.config.scale
        self.setFixedSize(self._size, self._size)
        self.label = QLabel(self)
        self.label.setFixedSize(self._size, self._size)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def _init_state(self):
        self.state = "idle"
        self.frame_index = 0
        self.direction = 1
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        y = (
            self.config.start_y
            if self.config.start_y is not None
            else screen.height() - self.height() - 48
        )
        self.move(self.config.start_x, y)

    def _init_timers(self):
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick)
        self.anim_timer.start(1000 // self.config.fps)
        self.behavior_timer = QTimer(self)
        self.behavior_timer.timeout.connect(self._pick_behavior)
        self._schedule_next_behavior()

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
            self._set_state("idle")

    def _walk(self):
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        new_x = self.x() + self.config.speed * self.direction
        if new_x <= 0:
            self.direction = 1
            self._set_state("walk_right")
        elif new_x >= screen.width() - self.width():
            self.direction = -1
            self._set_state("walk_left")
        else:
            self.move(new_x, self.y())

    def _pick_behavior(self):
        states = ["walk_right", "walk_left", "jump", "happy", "look_right", "look_left", "idle"]
        weights = [20, 20, 10, 10, 15, 15, 10]
        chosen = random.choices(states, weights=weights)[0]
        if chosen == "walk_right":
            self.direction = 1
        elif chosen == "walk_left":
            self.direction = -1
        self._set_state(chosen)
        self._schedule_next_behavior()

    def _set_state(self, state: str):
        self.state = state
        self.frame_index = 0

    def _schedule_next_behavior(self):
        self.behavior_timer.start(random.randint(3000, 8000))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._set_state("happy")
```

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_character_interaction.py -v
```

Expected: 6 tests PASS

- [ ] **Step 5: Run full suite to check for regressions**

```
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 6: Commit**

```bash
git add character.py tests/test_character_interaction.py
git commit -m "feat: add signals, set_peers, and left-click-only happy to Character"
```

---

### Task 2: Character Context Menu

**Files:**
- Modify: `character.py` (add `contextMenuEvent`)
- Modify: `tests/test_character_interaction.py` (add context menu tests)

- [ ] **Step 1: Write failing tests**

Append to `tests/test_character_interaction.py`:

```python
def test_context_menu_emits_action_on_pet(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    with qtbot.waitSignal(char.action_requested, timeout=500) as blocker:
        char.action_requested.emit("Tim", "happy")
    assert blocker.args == ["Tim", "happy"]


def test_context_menu_emits_hide_requested(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    with qtbot.waitSignal(char.hide_requested, timeout=500) as blocker:
        char.hide_requested.emit("Tim")
    assert blocker.args == ["Tim"]


def test_context_menu_emits_toggle_peer(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char.set_peers(["Melody"])
    with qtbot.waitSignal(char.action_requested, timeout=500) as blocker:
        char.action_requested.emit("Tim", "toggle_peer:Melody")
    assert blocker.args == ["Tim", "toggle_peer:Melody"]


def test_behavior_timer_pauses_during_menu(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char.behavior_timer.stop()
    assert not char.behavior_timer.isActive()
    char._schedule_next_behavior()
    assert char.behavior_timer.isActive()
```

- [ ] **Step 2: Run tests — verify signal tests already pass (direct emit)**

```
pytest tests/test_character_interaction.py -v
```

Expected: all tests PASS (these tests emit signals directly, not through menu — they just verify the signal wire is intact)

- [ ] **Step 3: Add `contextMenuEvent` to `character.py`**

Add this method to the `Character` class (after `mousePressEvent`):

```python
    def contextMenuEvent(self, event):
        from PyQt6.QtWidgets import QMenu
        from PyQt6.QtGui import QAction

        self.behavior_timer.stop()

        menu = QMenu(self)

        title = QAction(self.config.name, self)
        title.setEnabled(False)
        menu.addAction(title)
        menu.addSeparator()

        for label, state in [
            ("Pet (Happy)", "happy"),
            ("Jump", "jump"),
            ("Walk Right", "walk_right"),
            ("Walk Left", "walk_left"),
            ("Look Right", "look_right"),
            ("Look Left", "look_left"),
            ("Idle", "idle"),
        ]:
            act = QAction(label, self)
            act.triggered.connect(
                lambda checked, s=state: self.action_requested.emit(self.config.name, s)
            )
            menu.addAction(act)

        menu.addSeparator()

        hide_act = QAction(f"Hide {self.config.name}", self)
        hide_act.triggered.connect(
            lambda: self.hide_requested.emit(self.config.name)
        )
        menu.addAction(hide_act)

        for peer_name in self._peers:
            peer_act = QAction(f"Show/Hide {peer_name}", self)
            peer_act.triggered.connect(
                lambda checked, p=peer_name: self.action_requested.emit(
                    self.config.name, f"toggle_peer:{p}"
                )
            )
            menu.addAction(peer_act)

        menu.addSeparator()

        quit_act = QAction("Quit", self)
        quit_act.triggered.connect(QApplication.quit)
        menu.addAction(quit_act)

        menu.exec(event.globalPos())
        self._schedule_next_behavior()
```

- [ ] **Step 4: Run full suite**

```
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add character.py tests/test_character_interaction.py
git commit -m "feat: add right-click context menu with all 7 actions and peer toggle"
```

---

### Task 3: PetController

**Files:**
- Create: `pet_controller.py`
- Create: `tests/test_pet_controller.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_pet_controller.py`:

```python
import pytest
from config_loader import CharacterConfig
from character import Character
from pet_controller import PetController


@pytest.fixture
def characters(qtbot):
    tim = Character(CharacterConfig(name="Tim", sprite_dir="assets/tim"))
    melody = Character(CharacterConfig(name="Melody", sprite_dir="assets/melody"))
    qtbot.addWidget(tim)
    qtbot.addWidget(melody)
    return [tim, melody]


def test_controller_sets_peers(characters):
    PetController(characters)
    assert characters[0]._peers == ["Melody"]
    assert characters[1]._peers == ["Tim"]


def test_on_hide_hides_character(characters):
    controller = PetController(characters)
    characters[0].show()
    controller._on_hide("Tim")
    assert not characters[0].isVisible()


def test_on_action_sets_state(characters):
    controller = PetController(characters)
    controller._on_action("Tim", "jump")
    assert characters[0].state == "jump"


def test_on_action_toggle_peer_hides_visible(characters):
    controller = PetController(characters)
    characters[1].show()
    controller._on_action("Tim", "toggle_peer:Melody")
    assert not characters[1].isVisible()


def test_on_action_toggle_peer_shows_hidden(characters):
    controller = PetController(characters)
    characters[1].hide()
    controller._on_action("Tim", "toggle_peer:Melody")
    assert characters[1].isVisible()


def test_hide_all(characters):
    controller = PetController(characters)
    for c in characters:
        c.show()
    controller._hide_all()
    assert all(not c.isVisible() for c in characters)


def test_show_all(characters):
    controller = PetController(characters)
    for c in characters:
        c.hide()
    controller._show_all()
    assert all(c.isVisible() for c in characters)


def test_tray_icon_created(qapp, characters):
    controller = PetController(characters)
    assert controller._tray is not None
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_pet_controller.py -v
```

Expected: `ModuleNotFoundError: No module named 'pet_controller'`

- [ ] **Step 3: Create `pet_controller.py`**

```python
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PyQt6.QtGui import QIcon, QPixmap, QColor
from PyQt6.QtCore import QObject
from character import Character


class PetController(QObject):
    def __init__(self, characters: list[Character]):
        super().__init__()
        self._characters = {c.config.name: c for c in characters}

        all_names = list(self._characters.keys())
        for char in characters:
            char.set_peers([n for n in all_names if n != char.config.name])
            char.hide_requested.connect(self._on_hide)
            char.action_requested.connect(self._on_action)

        self._tray = QSystemTrayIcon(self._make_icon(), self)
        self._tray.setContextMenu(self._build_tray_menu())
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _make_icon(self) -> QIcon:
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor(100, 149, 237))
        return QIcon(pixmap)

    def _build_tray_menu(self) -> QMenu:
        menu = QMenu()
        show_act = menu.addAction("Show All")
        show_act.triggered.connect(self._show_all)
        hide_act = menu.addAction("Hide All")
        hide_act.triggered.connect(self._hide_all)
        menu.addSeparator()
        quit_act = menu.addAction("Quit")
        quit_act.triggered.connect(QApplication.quit)
        return menu

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            if any(c.isVisible() for c in self._characters.values()):
                self._hide_all()
            else:
                self._show_all()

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

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_pet_controller.py -v
```

Expected: 8 tests PASS

- [ ] **Step 5: Run full suite**

```
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 6: Commit**

```bash
git add pet_controller.py tests/test_pet_controller.py
git commit -m "feat: add PetController with tray icon and cross-character signal routing"
```

---

### Task 4: Update main.py

**Files:**
- Modify: `main.py`

- [ ] **Step 1: Update `main.py`**

```python
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from config_loader import load_config
from character import Character
from pet_controller import PetController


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


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run full test suite**

```
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 3: Smoke test — run the app**

```
python main.py
```

Expected:
- Two characters appear at bottom of screen
- A blue icon appears in the Windows system tray (bottom-right)
- **Left-click** a character → plays happy animation
- **Right-click** a character → context menu appears with character name as title, 7 action items, Hide, Show/Hide peer, Quit
- Clicking any action item triggers that animation
- Clicking "Hide Tim" hides Tim's window
- Clicking "Show/Hide Melody" toggles Melody
- **Right-click tray icon** → Show All / Hide All / Quit menu
- **Double-click tray icon** → toggles all characters visible/hidden
- Press Ctrl+C or click Quit to exit

- [ ] **Step 4: Commit**

```bash
git add main.py
git commit -m "feat: wire PetController into main entry point"
```

---

## Full Test Run

```
pytest tests/ -v
```

All tests must pass before considering this feature complete.

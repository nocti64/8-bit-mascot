# Pet Control Panel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a floating `QWidget` control panel that lists all characters with Show/Hide toggles and Show All / Hide All buttons, opened from the system tray menu.

**Architecture:** New `ControlPanel(QWidget)` emits signals for show/hide requests. `PetController` creates it, wires its signals to existing show/hide methods, and calls `_refresh_panel()` after every visibility change. The tray menu gains a "Control Panel" item at the top.

**Tech Stack:** Python 3.11+, PyQt6 (`QWidget`, `QVBoxLayout`, `QHBoxLayout`, `QPushButton`, `QLabel`, `QFrame`, `pyqtSignal`)

---

## File Map

| File | Change |
|---|---|
| `control_panel.py` | New — `ControlPanel(QWidget)`: character rows, toggle buttons, Show All/Hide All, signals |
| `pet_controller.py` | Add `_on_show`, `_refresh_panel`; create `ControlPanel`; update tray menu; call `_refresh_panel` after every visibility change |
| `tests/test_control_panel.py` | New — unit tests for ControlPanel widget |
| `tests/test_pet_controller_panel.py` | New — integration tests for PetController + ControlPanel wiring |

---

### Task 1: ControlPanel Widget

**Files:**
- Create: `control_panel.py`
- Create: `tests/test_control_panel.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_control_panel.py`:

```python
import pytest
from PyQt6.QtGui import QCloseEvent
from control_panel import ControlPanel


@pytest.fixture
def panel(qtbot):
    p = ControlPanel(["Tim", "Melody"])
    qtbot.addWidget(p)
    return p


def test_buttons_created_for_all_characters(panel):
    assert "Tim" in panel._buttons
    assert "Melody" in panel._buttons


def test_buttons_default_to_hide(panel):
    assert panel._buttons["Tim"].text() == "Hide"
    assert panel._buttons["Melody"].text() == "Hide"


def test_refresh_updates_hidden_character(panel):
    panel.refresh({"Melody"})
    assert panel._buttons["Tim"].text() == "Show"
    assert panel._buttons["Melody"].text() == "Hide"


def test_refresh_all_hidden(panel):
    panel.refresh(set())
    assert panel._buttons["Tim"].text() == "Show"
    assert panel._buttons["Melody"].text() == "Show"


def test_toggle_visible_emits_hide_requested(qtbot, panel):
    panel.refresh({"Tim"})
    with qtbot.waitSignal(panel.hide_requested, timeout=500) as blocker:
        panel._toggle("Tim")
    assert blocker.args == ["Tim"]


def test_toggle_hidden_emits_show_requested(qtbot, panel):
    panel.refresh(set())
    with qtbot.waitSignal(panel.show_requested, timeout=500) as blocker:
        panel._toggle("Tim")
    assert blocker.args == ["Tim"]


def test_close_hides_not_quits(qtbot, panel):
    panel.show()
    event = QCloseEvent()
    panel.closeEvent(event)
    assert not event.isAccepted()
    assert panel.isVisible()


def test_show_all_signal_exists(qtbot, panel):
    with qtbot.waitSignal(panel.show_all_requested, timeout=500):
        panel.show_all_requested.emit()


def test_hide_all_signal_exists(qtbot, panel):
    with qtbot.waitSignal(panel.hide_all_requested, timeout=500):
        panel.hide_all_requested.emit()
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_control_panel.py -v
```

Expected: `ModuleNotFoundError: No module named 'control_panel'`

- [ ] **Step 3: Create `control_panel.py`**

```python
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
)
from PyQt6.QtCore import Qt, pyqtSignal


class ControlPanel(QWidget):
    show_requested = pyqtSignal(str)
    hide_requested = pyqtSignal(str)
    show_all_requested = pyqtSignal()
    hide_all_requested = pyqtSignal()

    def __init__(self, character_names: list[str]):
        super().__init__()
        self._names = character_names
        self._buttons: dict[str, QPushButton] = {}
        self._build_ui()
        self.setWindowTitle("Pet Control Panel")
        self.setWindowFlags(
            Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setFixedWidth(240)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(12, 12, 12, 12)

        for name in self._names:
            row = QHBoxLayout()
            label = QLabel(name)
            label.setMinimumWidth(120)
            btn = QPushButton("Hide")
            btn.setFixedWidth(70)
            btn.clicked.connect(lambda checked, n=name: self._toggle(n))
            self._buttons[name] = btn
            row.addWidget(label)
            row.addWidget(btn)
            layout.addLayout(row)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)

        bottom = QHBoxLayout()
        show_all_btn = QPushButton("Show All")
        show_all_btn.clicked.connect(self.show_all_requested.emit)
        hide_all_btn = QPushButton("Hide All")
        hide_all_btn.clicked.connect(self.hide_all_requested.emit)
        bottom.addWidget(show_all_btn)
        bottom.addWidget(hide_all_btn)
        layout.addLayout(bottom)

    def _toggle(self, name: str):
        if self._buttons[name].text() == "Hide":
            self.hide_requested.emit(name)
        else:
            self.show_requested.emit(name)

    def refresh(self, visible_names: set[str]):
        for name, btn in self._buttons.items():
            btn.setText("Hide" if name in visible_names else "Show")

    def closeEvent(self, event):
        event.ignore()
        self.hide()
```

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_control_panel.py -v
```

Expected: 9 tests PASS

- [ ] **Step 5: Run full suite**

```
pytest tests/ -v
```

Expected: all PASS

- [ ] **Step 6: Commit**

```bash
git add control_panel.py tests/test_control_panel.py
git commit -m "feat: add ControlPanel widget with character toggle buttons"
```

---

### Task 2: PetController Integration

**Files:**
- Modify: `pet_controller.py`
- Create: `tests/test_pet_controller_panel.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_pet_controller_panel.py`:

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


def test_control_panel_created(characters):
    controller = PetController(characters)
    assert controller._control_panel is not None


def test_on_show_shows_character(characters):
    controller = PetController(characters)
    characters[0].hide()
    controller._on_show("Tim")
    assert characters[0].isVisible()


def test_on_hide_refreshes_panel(characters):
    controller = PetController(characters)
    characters[0].show()
    controller._on_hide("Tim")
    assert controller._control_panel._buttons["Tim"].text() == "Show"


def test_on_show_refreshes_panel(characters):
    controller = PetController(characters)
    characters[0].hide()
    controller._on_show("Tim")
    assert controller._control_panel._buttons["Tim"].text() == "Hide"


def test_show_all_refreshes_panel(characters):
    controller = PetController(characters)
    for c in characters:
        c.hide()
    controller._show_all()
    assert controller._control_panel._buttons["Tim"].text() == "Hide"
    assert controller._control_panel._buttons["Melody"].text() == "Hide"


def test_hide_all_refreshes_panel(characters):
    controller = PetController(characters)
    for c in characters:
        c.show()
    controller._hide_all()
    assert controller._control_panel._buttons["Tim"].text() == "Show"
    assert controller._control_panel._buttons["Melody"].text() == "Show"


def test_toggle_peer_refreshes_panel(characters):
    controller = PetController(characters)
    characters[1].show()
    controller._on_action("Tim", "toggle_peer:Melody")
    assert controller._control_panel._buttons["Melody"].text() == "Show"
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_pet_controller_panel.py -v
```

Expected: `AttributeError: 'PetController' object has no attribute '_control_panel'`

- [ ] **Step 3: Replace `pet_controller.py`**

```python
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PyQt6.QtGui import QIcon, QPixmap, QColor
from PyQt6.QtCore import QObject
from character import Character
from control_panel import ControlPanel


class PetController(QObject):
    def __init__(self, characters: list[Character]):
        super().__init__()
        self._characters = {c.config.name: c for c in characters}

        all_names = list(self._characters.keys())
        for char in characters:
            char.set_peers([n for n in all_names if n != char.config.name])
            char.hide_requested.connect(self._on_hide)
            char.action_requested.connect(self._on_action)

        self._control_panel = ControlPanel(all_names)
        self._control_panel.show_requested.connect(self._on_show)
        self._control_panel.hide_requested.connect(self._on_hide)
        self._control_panel.show_all_requested.connect(self._show_all)
        self._control_panel.hide_all_requested.connect(self._hide_all)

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
        panel_act = menu.addAction("Control Panel")
        panel_act.triggered.connect(self._control_panel.show)
        menu.addSeparator()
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

    def _on_show(self, name: str):
        self._characters[name].show()
        self._refresh_panel()

    def _on_hide(self, name: str):
        self._characters[name].hide()
        self._refresh_panel()

    def _on_action(self, name: str, action: str):
        if action.startswith("toggle_peer:"):
            peer_name = action.split(":", 1)[1]
            peer = self._characters[peer_name]
            peer.hide() if peer.isVisible() else peer.show()
            self._refresh_panel()
        else:
            self._characters[name]._set_state(action)

    def _show_all(self):
        for char in self._characters.values():
            char.show()
        self._refresh_panel()

    def _hide_all(self):
        for char in self._characters.values():
            char.hide()
        self._refresh_panel()

    def _refresh_panel(self):
        visible = {name for name, c in self._characters.items() if c.isVisible()}
        self._control_panel.refresh(visible)
```

- [ ] **Step 4: Run new tests**

```
pytest tests/test_pet_controller_panel.py -v
```

Expected: 7 tests PASS

- [ ] **Step 5: Run full suite**

```
pytest tests/ -v
```

Expected: all PASS

- [ ] **Step 6: Commit**

```bash
git add pet_controller.py tests/test_pet_controller_panel.py
git commit -m "feat: wire ControlPanel into PetController with refresh on every visibility change"
```

---

## Full Test Run

```
pytest tests/ -v
```

All tests must pass.

## Smoke Test

```
python main.py
```

Verify:
- Two characters appear at bottom of screen
- Right-click tray icon → menu now has **"Control Panel"** at top
- Click "Control Panel" → small window appears with Tim / Melody rows, each with a "Hide" button, and "Show All" / "Hide All" at the bottom
- Click "Hide Tim" button → Tim disappears, button changes to "Show"
- Click "Show" → Tim reappears, button changes back to "Hide"
- Right-click character → "Hide [Name]" → control panel button updates automatically
- "Show All" / "Hide All" buttons work and update all buttons
- Close button on control panel hides it (does not quit app)
- Reopen from tray → same panel appears again

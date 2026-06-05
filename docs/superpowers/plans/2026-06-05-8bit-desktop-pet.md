# 8-bit Desktop Pet Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows 11 desktop pet app where Tim and Melody (pixel art characters) live on screen, animate independently, and react to clicks — driven entirely by per-character YAML config files.

**Architecture:** One transparent PyQt6 `QWidget` per character, always-on-top, no frame. A sprite sheet loader slices PNG frames; a state machine controls behavior; a `QTimer` drives animation. `main.py` scans `characters/*.yaml` and spawns one window per file found.

**Tech Stack:** Python 3.11+, PyQt6, PyYAML, pytest, pytest-qt, Pillow (dev only, for placeholder sprite generation)

---

## File Map

| File | Responsibility |
|---|---|
| `config_loader.py` | Parse `characters/*.yaml` into `CharacterConfig` dataclass |
| `sprite_sheet.py` | Load PNG, slice into `QPixmap` frame list; derive walk_left by flipping walk_right |
| `character.py` | `Character(QWidget)`: transparent window, animation timer, state machine |
| `main.py` | Discover configs, create `QApplication`, spawn one `Character` per config |
| `characters/tim.yaml` | Tim's config |
| `characters/melody.yaml` | Melody's config |
| `assets/tim/*.png` | Tim's sprite sheets (one PNG per state, horizontal strip of 64×64 frames) |
| `assets/melody/*.png` | Melody's sprite sheets (same structure) |
| `scripts/make_placeholders.py` | Generate colored solid-color PNGs for dev/testing before real sprites exist |
| `requirements.txt` | All dependencies |
| `tests/test_config_loader.py` | Unit tests for config loading |
| `tests/test_sprite_sheet.py` | Unit tests for frame slicing and flip |
| `tests/test_character.py` | Widget tests for Character (window flags, size, state machine, click) |

**Sprite states and PNG files per character:**

| State | Frames | PNG file |
|---|---|---|
| idle | 2 | `idle.png` |
| walk_right | 4 | `walk_right.png` |
| walk_left | — | derived (walk_right flipped in code, no PNG) |
| jump | 3 | `jump.png` |
| happy | 4 | `happy.png` |
| look_right | 2 | `look_right.png` |
| look_left | 2 | `look_left.png` |

---

### Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `characters/tim.yaml`
- Create: `characters/melody.yaml`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create directories**

```powershell
mkdir assets\tim, assets\melody, characters, tests, scripts
```

- [ ] **Step 2: Create `requirements.txt`**

```
PyQt6>=6.6.0
PyYAML>=6.0
pytest>=8.0
pytest-qt>=4.4
Pillow>=10.0
```

- [ ] **Step 3: Install dependencies**

```
pip install -r requirements.txt
```

- [ ] **Step 4: Create `characters/tim.yaml`**

```yaml
name: Tim
sprite_dir: assets/tim
speed: 2
scale: 2
start_x: 200
start_y: null
fps: 8
```

- [ ] **Step 5: Create `characters/melody.yaml`**

```yaml
name: Melody
sprite_dir: assets/melody
speed: 2
scale: 2
start_x: 600
start_y: null
fps: 8
```

- [ ] **Step 6: Create empty `tests/__init__.py`**

Create the file (leave it empty).

- [ ] **Step 7: Commit**

```bash
git add requirements.txt characters/ tests/__init__.py
git commit -m "chore: project setup — deps, character configs, test scaffold"
```

---

### Task 2: Config Loader

**Files:**
- Create: `config_loader.py`
- Create: `tests/test_config_loader.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_config_loader.py`:

```python
from config_loader import CharacterConfig, load_config


def test_load_required_fields(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: TestChar\nsprite_dir: assets/test\n")
    config = load_config(str(f))
    assert config.name == "TestChar"
    assert config.sprite_dir == "assets/test"


def test_load_defaults(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: A\nsprite_dir: assets/a\n")
    config = load_config(str(f))
    assert config.speed == 2
    assert config.scale == 2
    assert config.start_x == 200
    assert config.start_y is None
    assert config.fps == 8


def test_load_overrides(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text(
        "name: B\nsprite_dir: assets/b\n"
        "speed: 4\nscale: 3\nstart_x: 500\nstart_y: 100\nfps: 12\n"
    )
    config = load_config(str(f))
    assert config.speed == 4
    assert config.scale == 3
    assert config.start_x == 500
    assert config.start_y == 100
    assert config.fps == 12


def test_unknown_keys_are_ignored(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: C\nsprite_dir: assets/c\nunknown_key: 99\n")
    config = load_config(str(f))
    assert config.name == "C"
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_config_loader.py -v
```

Expected: `ModuleNotFoundError: No module named 'config_loader'`

- [ ] **Step 3: Create `config_loader.py`**

```python
from dataclasses import dataclass
from typing import Optional
import yaml


@dataclass
class CharacterConfig:
    name: str
    sprite_dir: str
    speed: int = 2
    scale: int = 2
    start_x: int = 200
    start_y: Optional[int] = None
    fps: int = 8


def load_config(path: str) -> CharacterConfig:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    known = set(CharacterConfig.__dataclass_fields__)
    return CharacterConfig(**{k: v for k, v in data.items() if k in known})
```

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_config_loader.py -v
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add config_loader.py tests/test_config_loader.py
git commit -m "feat: add CharacterConfig dataclass and YAML config loader"
```

---

### Task 3: Placeholder Sprite Generator

**Files:**
- Create: `scripts/make_placeholders.py`

Generates solid-color PNG sprite sheets so the app can run before AI sprites exist. Run this once; re-run after adding new characters.

- [ ] **Step 1: Create `scripts/make_placeholders.py`**

```python
"""Generate solid-color placeholder sprite sheets for dev/testing."""
from pathlib import Path
from PIL import Image

SPRITE_FILES = {
    "idle": 2,
    "walk_right": 4,
    "jump": 3,
    "happy": 4,
    "look_right": 2,
    "look_left": 2,
}

CHARACTERS = {
    "tim": (100, 149, 237, 255),      # cornflower blue
    "melody": (255, 105, 180, 255),   # hot pink
}

FRAME_SIZE = 64


def make_sheet(path: Path, frame_count: int, color: tuple):
    img = Image.new("RGBA", (FRAME_SIZE * frame_count, FRAME_SIZE), (0, 0, 0, 0))
    for i in range(frame_count):
        frame = Image.new("RGBA", (FRAME_SIZE, FRAME_SIZE), color)
        img.paste(frame, (i * FRAME_SIZE, 0))
    img.save(path)


if __name__ == "__main__":
    for char_name, color in CHARACTERS.items():
        char_dir = Path("assets") / char_name
        char_dir.mkdir(parents=True, exist_ok=True)
        for state, count in SPRITE_FILES.items():
            make_sheet(char_dir / f"{state}.png", count, color)
        print(f"Generated {char_name} sprites → {char_dir}/")
```

- [ ] **Step 2: Run the script**

```
python scripts/make_placeholders.py
```

Expected output:
```
Generated tim sprites → assets\tim\
Generated melody sprites → assets\melody\
```

Verify: `ls assets/tim/` should show `idle.png walk_right.png jump.png happy.png look_right.png look_left.png`

- [ ] **Step 3: Add assets to .gitignore (they're generated, not source)**

Create or append `.gitignore`:

```
assets/
dist/
build/
__pycache__/
*.pyc
.pytest_cache/
```

- [ ] **Step 4: Commit**

```bash
git add scripts/make_placeholders.py .gitignore
git commit -m "feat: add placeholder sprite generator script"
```

---

### Task 4: Sprite Sheet Loader

**Files:**
- Create: `sprite_sheet.py`
- Create: `tests/test_sprite_sheet.py`

Depends on: Task 3 (placeholder PNGs must exist in `assets/`)

- [ ] **Step 1: Write the failing tests**

Create `tests/test_sprite_sheet.py`:

```python
from sprite_sheet import load_frames, flip_horizontal


def test_load_frames_count(qapp):
    frames = load_frames("assets/tim/idle.png", 2)
    assert len(frames) == 2


def test_load_frames_width(qapp):
    frames = load_frames("assets/tim/walk_right.png", 4)
    assert all(f.width() == 64 for f in frames)


def test_load_frames_height(qapp):
    frames = load_frames("assets/tim/walk_right.png", 4)
    assert all(f.height() == 64 for f in frames)


def test_flip_horizontal_count(qapp):
    frames = load_frames("assets/tim/walk_right.png", 4)
    flipped = flip_horizontal(frames)
    assert len(flipped) == 4


def test_flip_horizontal_preserves_dimensions(qapp):
    frames = load_frames("assets/tim/walk_right.png", 4)
    flipped = flip_horizontal(frames)
    assert all(f.width() == 64 and f.height() == 64 for f in flipped)
```

(`qapp` is provided automatically by pytest-qt — no import needed.)

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_sprite_sheet.py -v
```

Expected: `ModuleNotFoundError: No module named 'sprite_sheet'`

- [ ] **Step 3: Create `sprite_sheet.py`**

```python
from PyQt6.QtGui import QPixmap, QTransform


def load_frames(path: str, frame_count: int) -> list[QPixmap]:
    sheet = QPixmap(path)
    frame_width = sheet.width() // frame_count
    return [
        sheet.copy(i * frame_width, 0, frame_width, sheet.height())
        for i in range(frame_count)
    ]


def flip_horizontal(frames: list[QPixmap]) -> list[QPixmap]:
    transform = QTransform().scale(-1, 1)
    return [f.transformed(transform) for f in frames]
```

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_sprite_sheet.py -v
```

Expected: 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add sprite_sheet.py tests/test_sprite_sheet.py
git commit -m "feat: add sprite sheet loader with horizontal flip"
```

---

### Task 5: Character Widget + Animation + State Machine

**Files:**
- Create: `character.py`
- Create: `tests/test_character.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_character.py`:

```python
import pytest
from PyQt6.QtCore import Qt, QPoint
from config_loader import CharacterConfig
from character import Character


@pytest.fixture
def config():
    return CharacterConfig(name="Tim", sprite_dir="assets/tim")


def test_window_flags(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    assert char.windowFlags() & Qt.WindowType.FramelessWindowHint
    assert char.windowFlags() & Qt.WindowType.WindowStaysOnTopHint


def test_window_size(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    expected = 64 * config.scale
    assert char.width() == expected
    assert char.height() == expected


def test_initial_state_is_idle(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    assert char.state == "idle"


def test_set_state_resets_frame_index(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char.frame_index = 3
    char._set_state("jump")
    assert char.state == "jump"
    assert char.frame_index == 0


def test_click_triggers_happy(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    qtbot.mouseClick(char, Qt.MouseButton.LeftButton, pos=QPoint(32, 32))
    assert char.state == "happy"


def test_walk_left_sprites_exist(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    assert "walk_left" in char.sprites
    assert len(char.sprites["walk_left"]) == 4
```

- [ ] **Step 2: Run tests — verify they fail**

```
pytest tests/test_character.py -v
```

Expected: `ModuleNotFoundError: No module named 'character'`

- [ ] **Step 3: Create `character.py`**

```python
import random
from pathlib import Path
from PyQt6.QtWidgets import QWidget, QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QTransform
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
    def __init__(self, config: CharacterConfig):
        super().__init__()
        self.config = config
        self._load_sprites()
        self._init_window()
        self._init_state()
        self._init_timers()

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
        size = 64 * self.config.scale
        self.setFixedSize(size, size)
        self.label = QLabel(self)
        self.label.setFixedSize(size, size)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def _init_state(self):
        self.state = "idle"
        self.frame_index = 0
        self.direction = 1
        screen = self.screen().availableGeometry()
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
        size = 64 * self.config.scale
        pixmap = frames[self.frame_index].scaled(
            size,
            size,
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
        screen = self.screen().availableGeometry()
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
        self._set_state("happy")
```

- [ ] **Step 4: Run tests — verify they pass**

```
pytest tests/test_character.py -v
```

Expected: 6 tests PASS

- [ ] **Step 5: Commit**

```bash
git add character.py tests/test_character.py
git commit -m "feat: add Character widget with animation, state machine, and click interaction"
```

---

### Task 6: Main Entry Point

**Files:**
- Create: `main.py`

- [ ] **Step 1: Run the full test suite — confirm green before wiring up main**

```
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 2: Create `main.py`**

```python
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from config_loader import load_config
from character import Character


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    characters = []
    for config_path in sorted(Path("characters").glob("*.yaml")):
        config = load_config(str(config_path))
        char = Character(config)
        char.show()
        characters.append(char)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Run the app — smoke test**

```
python main.py
```

Expected: two solid-color squares appear at the bottom of the screen — blue (Tim, left) and pink (Melody, right). After 3–8 seconds each character randomly starts walking, jumping, or looking around. Click a character → it plays the happy animation then returns to idle. Press Ctrl+C in the terminal to quit.

- [ ] **Step 4: Commit**

```bash
git add main.py
git commit -m "feat: add main entry point — discovers configs and spawns character windows"
```

---

### Task 7: Packaging

**Files:**
- No new source files

- [ ] **Step 1: Install PyInstaller**

```
pip install pyinstaller
```

- [ ] **Step 2: Build the executable**

```
pyinstaller --onefile --windowed --add-data "assets;assets" --add-data "characters;characters" --name 8bit-pets main.py
```

- [ ] **Step 3: Run the packaged executable**

```
dist\8bit-pets.exe
```

Expected: same behavior as `python main.py` but no terminal window appears.

- [ ] **Step 4: Add build output to .gitignore**

Append to `.gitignore`:
```
dist/
build/
*.spec
```

```bash
git add .gitignore
git commit -m "chore: exclude PyInstaller build output from git"
```

---

## Full Test Run

```
pytest tests/ -v
```

Expected: all tests PASS before packaging.

---

## Replacing Placeholder Sprites with AI Art

Once AI-generated sprites are ready, drop the real PNGs into `assets/tim/` and `assets/melody/` replacing the placeholders. No code changes required.

Each sprite sheet must be a **horizontal strip of 64×64 px RGBA PNG frames**:

| File | Width | Height |
|---|---|---|
| `idle.png` | 128px (2 × 64) | 64px |
| `walk_right.png` | 256px (4 × 64) | 64px |
| `jump.png` | 192px (3 × 64) | 64px |
| `happy.png` | 256px (4 × 64) | 64px |
| `look_right.png` | 128px (2 × 64) | 64px |
| `look_left.png` | 128px (2 × 64) | 64px |

`walk_left` is derived from `walk_right` automatically — do not create a `walk_left.png`.

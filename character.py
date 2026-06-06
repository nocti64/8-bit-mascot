import random
from pathlib import Path
from PyQt6.QtWidgets import QWidget, QLabel, QApplication
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from config_loader import CharacterConfig
from sprite_sheet import load_frames

SPRITE_FILES = {
    "idle": 2,
    "walk_right": 6,
    "walk_left": 6,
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

_STATE_TRANSITIONS = {
    "sit_down": "sit_idle",
    "sit_idle": "sit_idle",
    "stand_up": "idle",
}

_STANDING_BEHAVIORS = [
    "walk_right", "walk_left", "jump", "happy",
    "look_right", "look_left", "idle", "sit_down", "wave", "eat_fries",
]
_STANDING_WEIGHTS = [15, 15, 10, 10, 10, 10, 5, 10, 10, 5]


class Character(QWidget):
    hide_requested = pyqtSignal(str)
    action_requested = pyqtSignal(str, str)

    def __init__(self, config: CharacterConfig):
        super().__init__()
        self.config = config
        self._peers: list[str] = []
        self._drag_start = None
        self._drag_origin = None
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
            path = sprite_dir / f"{state}.png"
            try:
                self.sprites[state] = load_frames(str(path), count)
            except FileNotFoundError:
                pass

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
        if self.state not in self.sprites:
            self._set_state("idle")
            return
        frames = self.sprites[self.state]
        pixmap = frames[self.frame_index].scaled(
            self._size,
            self._size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        self.label.setPixmap(pixmap)
        self.frame_index = (self.frame_index + 1) % len(frames)

        if self.state == "walk_right":
            self.direction = 1  # always enforce direction matches state
            self._walk()
        elif self.state == "walk_left":
            self.direction = -1  # always enforce direction matches state
            self._walk()
        elif self.frame_index == 0:
            self._set_state(_STATE_TRANSITIONS.get(self.state, "idle"))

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

    def _set_state(self, state: str):
        self.state = state
        self.frame_index = 0

    def _schedule_next_behavior(self):
        self.behavior_timer.start(random.randint(3000, 8000))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start = event.globalPosition().toPoint()
            self._drag_origin = self.pos()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_start is not None:
            delta = event.globalPosition().toPoint() - self._drag_start
            self.move(self._drag_origin + delta)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start is not None:
            delta = event.globalPosition().toPoint() - self._drag_start
            if delta.manhattanLength() < 5:
                self._set_state("happy")
            self._drag_start = None
            self._drag_origin = None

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

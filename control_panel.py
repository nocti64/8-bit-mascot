from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QApplication,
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

        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        line2.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line2)

        quit_btn = QPushButton("Quit App")
        quit_btn.clicked.connect(QApplication.quit)
        layout.addWidget(quit_btn)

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

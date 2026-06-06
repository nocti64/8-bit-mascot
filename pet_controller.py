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

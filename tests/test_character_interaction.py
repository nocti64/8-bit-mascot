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

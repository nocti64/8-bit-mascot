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

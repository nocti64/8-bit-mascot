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

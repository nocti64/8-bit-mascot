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
    assert len(char.sprites["walk_left"]) == 6


def test_new_sprites_loaded(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    expected = {"sit_down": 3, "sit_idle": 2, "stand_up": 3, "wave": 3, "eat_fries": 4}
    for state, count in expected.items():
        assert state in char.sprites, f"missing sprite: {state}"
        assert len(char.sprites[state]) == count, f"{state}: expected {count} frames"


def test_sit_down_transitions_to_sit_idle(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_down")
    for _ in range(3):
        char._tick()
    assert char.state == "sit_idle"


def test_sit_idle_loops(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_idle")
    for _ in range(2):
        char._tick()
    assert char.state == "sit_idle"


def test_stand_up_transitions_to_idle(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("stand_up")
    for _ in range(3):
        char._tick()
    assert char.state == "idle"


def test_pick_behavior_when_sitting_always_stands_up(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("sit_idle")
    for _ in range(20):
        char._pick_behavior()
        assert char.state == "stand_up", "Expected stand_up while in sit_idle"
        char._set_state("sit_idle")


def test_pick_behavior_includes_new_standing_states(qtbot, config):
    char = Character(config)
    qtbot.addWidget(char)
    char._set_state("idle")
    seen = set()
    for _ in range(500):
        char._pick_behavior()
        seen.add(char.state)
        char._set_state("idle")
    assert "sit_down" in seen
    assert "wave" in seen
    assert "eat_fries" in seen

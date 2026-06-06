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

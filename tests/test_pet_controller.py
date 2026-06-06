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


def test_controller_sets_peers(characters):
    PetController(characters)
    assert characters[0]._peers == ["Melody"]
    assert characters[1]._peers == ["Tim"]


def test_on_hide_hides_character(characters):
    controller = PetController(characters)
    characters[0].show()
    controller._on_hide("Tim")
    assert not characters[0].isVisible()


def test_on_action_sets_state(characters):
    controller = PetController(characters)
    controller._on_action("Tim", "jump")
    assert characters[0].state == "jump"


def test_on_action_toggle_peer_hides_visible(characters):
    controller = PetController(characters)
    characters[1].show()
    controller._on_action("Tim", "toggle_peer:Melody")
    assert not characters[1].isVisible()


def test_on_action_toggle_peer_shows_hidden(characters):
    controller = PetController(characters)
    characters[1].hide()
    controller._on_action("Tim", "toggle_peer:Melody")
    assert characters[1].isVisible()


def test_hide_all(characters):
    controller = PetController(characters)
    for c in characters:
        c.show()
    controller._hide_all()
    assert all(not c.isVisible() for c in characters)


def test_show_all(characters):
    controller = PetController(characters)
    for c in characters:
        c.hide()
    controller._show_all()
    assert all(c.isVisible() for c in characters)


def test_tray_icon_created(qapp, characters):
    controller = PetController(characters)
    assert controller._tray is not None

import pytest
from PyQt6.QtGui import QCloseEvent
from control_panel import ControlPanel


@pytest.fixture
def panel(qtbot):
    p = ControlPanel(["Tim", "Melody"])
    qtbot.addWidget(p)
    return p


def test_buttons_created_for_all_characters(panel):
    assert "Tim" in panel._buttons
    assert "Melody" in panel._buttons


def test_buttons_default_to_hide(panel):
    assert panel._buttons["Tim"].text() == "Hide"
    assert panel._buttons["Melody"].text() == "Hide"


def test_refresh_updates_hidden_character(panel):
    panel.refresh({"Melody"})
    assert panel._buttons["Tim"].text() == "Show"
    assert panel._buttons["Melody"].text() == "Hide"


def test_refresh_all_hidden(panel):
    panel.refresh(set())
    assert panel._buttons["Tim"].text() == "Show"
    assert panel._buttons["Melody"].text() == "Show"


def test_toggle_visible_emits_hide_requested(qtbot, panel):
    panel.refresh({"Tim"})
    with qtbot.waitSignal(panel.hide_requested, timeout=500) as blocker:
        panel._toggle("Tim")
    assert blocker.args == ["Tim"]


def test_toggle_hidden_emits_show_requested(qtbot, panel):
    panel.refresh(set())
    with qtbot.waitSignal(panel.show_requested, timeout=500) as blocker:
        panel._toggle("Tim")
    assert blocker.args == ["Tim"]


def test_close_hides_not_quits(qtbot, panel):
    panel.show()
    event = QCloseEvent()
    panel.closeEvent(event)
    assert not event.isAccepted()
    assert not panel.isVisible()


def test_show_all_signal_exists(qtbot, panel):
    with qtbot.waitSignal(panel.show_all_requested, timeout=500):
        panel.show_all_requested.emit()


def test_hide_all_signal_exists(qtbot, panel):
    with qtbot.waitSignal(panel.hide_all_requested, timeout=500):
        panel.hide_all_requested.emit()

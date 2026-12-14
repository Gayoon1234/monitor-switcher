from PySide6.QtWidgets import QLabel, QPushButton

from app.events import EventHook
from app.models.automation import (
    Action,
    ActionType,
    Automation,
    Trigger,
    TriggerType,
)
from app.models.config import ConfigKey
from app.models.display import Display
from app.ui.widgets.automations_card import AutomationCard
from app.ui.pages.automations import AutomationsPage
from app.ui.widgets.automation_editor import ActionWidget, AutomationEditor


class RepositoryStub:
    def __init__(self, automations=None):
        self.automations = automations or []
        self.config_changed = EventHook()

    def get_config(self, key):
        assert key is ConfigKey.AUTOMATIONS
        return self.automations

    def update_config(self, key, automations):
        assert key is ConfigKey.AUTOMATIONS
        self.automations = list(automations)
        self.config_changed.emit(key)


class DisplayServiceStub:
    def __init__(self, displays=None):
        self.displays = displays or []

    def get_displays(self):
        return self.displays


class UsbServiceStub:
    def get_configured_devices(self):
        return []


def make_automation(name, enabled):
    return Automation(
        id=f"{name.lower()}-id",
        name=name,
        enabled=enabled,
        trigger=Trigger(
            TriggerType.DEVICE_CONNECTED,
            "USB\\DEVICE",
        ),
        actions=[
            Action(
                ActionType.SWITCH_INPUT,
                "display-1",
                "HDMI1",
            )
        ],
    )


def test_automations_page_shows_empty_state(qapp):
    page = AutomationsPage(
        RepositoryStub(),
        DisplayServiceStub(),
        UsbServiceStub(),
    )

    assert page.summary.text() == "Nothing is running yet"
    assert page.automations_layout.count() == 1
    assert page.automations_layout.itemAt(0).widget() is page.empty_state
    assert page.add_button.text() == "＋  Add automation"


def test_automations_page_summarizes_and_displays_cards(qapp):
    automations = [
        make_automation("Dock connects", True),
        make_automation("Console connects", False),
    ]
    page = AutomationsPage(
        RepositoryStub(automations),
        DisplayServiceStub(),
        UsbServiceStub(),
    )

    assert page.summary.text() == "2 automations  ·  1 enabled"
    assert page.automations_layout.count() == 2
    assert page.automations_layout.itemAt(0).widget().objectName() == (
        "automationCard"
    )
    enabled_status = page.automations_layout.itemAt(0).widget().findChild(
        type(page.empty_state),
        "automationStatus",
    )
    assert enabled_status.text() == ""
    assert enabled_status.pixmap().isNull() is False
    assert enabled_status.accessibleName() == "Enabled"
    assert enabled_status.toolTip() == "Enabled"
    disabled_status = page.automations_layout.itemAt(1).widget().findChild(
        type(page.empty_state),
        "automationStatus",
    )
    assert disabled_status.text() == ""
    assert disabled_status.pixmap().isNull() is False
    assert disabled_status.accessibleName() == "Disabled"
    assert disabled_status.toolTip() == "Disabled"
    card = page.automations_layout.itemAt(0).widget()
    edit_button = card.findChild(QPushButton, "editButton")
    delete_button = card.findChild(QPushButton, "dangerButton")
    assert edit_button is not None
    assert edit_button.icon().isNull() is False
    assert edit_button.iconSize().width() > 0
    assert edit_button.accessibleName() == "Edit automation"
    assert delete_button is not None
    assert delete_button.icon().isNull() is False
    assert delete_button.iconSize().width() > 0
    assert delete_button.accessibleName() == "Delete automation"


def test_automation_card_action_buttons_emit_automation(qapp):
    automation = make_automation("Dock connects", True)
    card = AutomationCard(
        automation,
        DisplayServiceStub(),
        UsbServiceStub(),
    )
    card.resize(320, 220)
    card.show()
    qapp.processEvents()
    edit_button = card.findChild(QPushButton, "editButton")
    delete_button = card.findChild(QPushButton, "dangerButton")
    assert edit_button is not None
    assert delete_button is not None
    assert edit_button.width() > 40
    assert delete_button.width() > 40
    assert card.width() == 320
    edit_requests = []
    delete_requests = []
    card.edit_requested.connect(edit_requests.append)
    card.delete_requested.connect(delete_requests.append)

    edit_button.click()
    delete_button.click()

    assert edit_requests == [automation]
    assert delete_requests == [automation]
    card.close()


def test_automations_page_refreshes_when_config_changes(qapp):
    repository = RepositoryStub([make_automation("Before", True)])
    page = AutomationsPage(
        repository,
        DisplayServiceStub(),
        UsbServiceStub(),
    )

    repository.update_config(
        ConfigKey.AUTOMATIONS,
        [
            make_automation("After one", True),
            make_automation("After two", False),
        ],
    )

    assert page.summary.text() == "2 automations  ·  1 enabled"
    assert page.automations_layout.count() == 2
    page.close()


def test_do_nothing_action_disables_display_controls(qapp):
    action = ActionWidget(
        displays=[],
        action=Action(ActionType.DO_NOTHING),
    )

    assert not action.display_combo.isEnabled()
    assert not action.input_combo.isEnabled()
    assert not action.brightness_spin.isEnabled()


def test_brightness_action_editor_selects_display_and_value(qapp):
    display = Display(
        id="display-1",
        name="Main Display",
        windows_device_id="DISPLAY\\MAIN",
        inputs=[],
    )
    action_widget = ActionWidget([display])
    action_widget.type_combo.setCurrentIndex(
        action_widget.type_combo.findData(ActionType.SET_BRIGHTNESS)
    )
    action_widget.brightness_spin.setValue(73)

    action = action_widget.get_action()

    assert action_widget.display_combo.isEnabled()
    assert not action_widget.input_combo.isEnabled()
    assert action_widget.brightness_spin.isEnabled()
    assert action_widget.brightness_spin.value() == 73
    assert action.type is ActionType.SET_BRIGHTNESS
    assert action.display_id == "display-1"
    assert action.input_id is None
    assert action.brightness == 73


def test_brightness_action_defaults_to_zero(qapp):
    action_widget = ActionWidget([])
    action_widget.type_combo.setCurrentIndex(
        action_widget.type_combo.findData(ActionType.SET_BRIGHTNESS)
    )

    assert action_widget.brightness_spin.value() == 0
    assert action_widget.get_action().brightness == 0


def test_automation_card_shows_brightness_action(qapp):
    automation = make_automation("Set desk brightness", True)
    automation.actions = [
        Action(
            ActionType.SET_BRIGHTNESS,
            display_id="display-1",
            brightness=73,
        )
    ]
    display = Display(
        id="display-1",
        name="Main Display",
        windows_device_id="DISPLAY\\MAIN",
        inputs=[],
    )
    card = AutomationCard(
        automation,
        DisplayServiceStub([display]),
        UsbServiceStub(),
    )

    assert any(
        label.text() == "Main Display  →  Brightness 73%"
        for label in card.findChildren(QLabel)
    )


def test_add_action_button_adds_action_to_existing_automation(qapp):
    editor = AutomationEditor(
        DisplayServiceStub(),
        UsbServiceStub(),
        make_automation("Dock connects", True),
    )
    add_action_button = next(
        button
        for button in editor.findChildren(QPushButton)
        if button.text() == "＋  Add action"
    )

    add_action_button.click()

    assert len(editor.action_widgets) == 2
    assert editor.action_widgets[1].action is None
    editor.close()

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)

from app.models.automation import ActionType, TriggerType
from app.services.theme_service import get_stable_card_color
from app.ui.widgets.action_icons import (
    create_action_icon,
    set_automation_status_icon,
)


class AutomationCard(QFrame):

    edit_requested = Signal(object)
    delete_requested = Signal(object)

    def __init__(
        self,
        automation,
        display_service,
        usb_service,
    ):
        super().__init__()

        self.automation = automation
        self.display_service = display_service
        self.usb_service = usb_service
        self.setProperty(
            "cardColor",
            get_stable_card_color(automation.id),
        )

        self._setup_ui()

    def _setup_ui(self):
        self.setObjectName("automationCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)

        name = QLabel(self.automation.name or "Unnamed automation")
        name.setObjectName("cardTitle")
        name.setWordWrap(True)

        status = QLabel()
        status.setObjectName("automationStatus")
        status.setProperty(
            "automationState",
            "enabled" if self.automation.enabled else "disabled",
        )
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        set_automation_status_icon(status, self.automation.enabled)

        header.addWidget(name, 1)
        header.addWidget(status, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(header)

        trigger_heading = QLabel("WHEN")
        trigger_heading.setObjectName("eyebrow")
        trigger = self.automation.trigger
        trigger_text = {
            TriggerType.DEVICE_CONNECTED: "Device connects",
            TriggerType.DEVICE_DISCONNECTED: "Device disconnects",
        }.get(trigger.type, trigger.type.value.replace("_", " ").title())
        device_name = self._device_name(trigger.device_id)
        trigger_detail = QLabel(f"{trigger_text}  ·  {device_name}")
        trigger_detail.setObjectName("automationStep")
        trigger_detail.setWordWrap(True)
        layout.addWidget(trigger_heading)
        layout.addWidget(trigger_detail)

        actions_heading = QLabel("THEN")
        actions_heading.setObjectName("eyebrow")
        layout.addWidget(actions_heading)

        display_names = {
            display.id: display.name
            for display in self.display_service.get_displays()
        }
        for action in self.automation.actions:
            if action.type == ActionType.SWITCH_INPUT:
                display_name = display_names.get(
                    action.display_id,
                    action.display_id or "Unknown display",
                )
                action_text = f"{display_name}  →  {action.input_id or 'Unknown input'}"
            elif action.type == ActionType.SET_BRIGHTNESS:
                display_name = display_names.get(
                    action.display_id,
                    action.display_id or "Unknown display",
                )
                brightness = (
                    f"{action.brightness}%"
                    if action.brightness is not None
                    else "Unknown"
                )
                action_text = f"{display_name}  →  Brightness {brightness}"
            elif action.type == ActionType.DO_NOTHING:
                action_text = "Do nothing"
            else:
                action_text = action.type.value.replace("_", " ").title()

            action_label = QLabel(action_text)
            action_label.setObjectName("automationStep")
            action_label.setWordWrap(True)
            layout.addWidget(action_label)

        if not self.automation.actions:
            no_actions = QLabel("No actions configured")
            no_actions.setObjectName("mutedText")
            layout.addWidget(no_actions)

        buttons_layout = QHBoxLayout()

        edit_button = QPushButton()
        edit_button.setObjectName("editButton")
        edit_button.setToolTip("Edit automation")
        edit_button.setAccessibleName("Edit automation")
        edit_button.setFixedHeight(32)
        edit_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        edit_button.setIconSize(QSize(18, 18))
        edit_button.ensurePolished()
        edit_button.setIcon(
            create_action_icon(
                "edit",
                edit_button.palette().color(QPalette.ColorRole.ButtonText),
            )
        )
        edit_button.clicked.connect(self._request_edit)

        delete_button = QPushButton()
        delete_button.setObjectName("dangerButton")
        delete_button.setToolTip("Delete automation")
        delete_button.setAccessibleName("Delete automation")
        delete_button.setFixedHeight(32)
        delete_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        delete_button.setIconSize(QSize(18, 18))
        delete_button.ensurePolished()
        delete_button.setIcon(
            create_action_icon(
                "delete",
                delete_button.palette().color(QPalette.ColorRole.ButtonText),
            )
        )
        delete_button.clicked.connect(self._request_delete)

        buttons_layout.addWidget(edit_button, 1)
        buttons_layout.addWidget(delete_button, 1)
        layout.addLayout(buttons_layout)

    def _request_edit(self):
        self.edit_requested.emit(self.automation)

    def _request_delete(self):
        self.delete_requested.emit(self.automation)

    def _device_name(self, device_id):
        for device in self.usb_service.get_configured_devices():
            if device.windows_device_id == device_id:
                return device.nickname
        return device_id or "Unknown device"

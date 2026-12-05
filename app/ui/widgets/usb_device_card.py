from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QPalette

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QInputDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)
from app.services.theme_service import get_stable_card_color
from app.ui.widgets.action_icons import (
    create_action_icon,
    set_connected_status_icon,
)


class UsbDeviceCard(QFrame):

    add_device_requested = Signal(object, str)
    edit_device_requested = Signal(object)
    delete_device_requested = Signal(object)

    def __init__(
        self,
        device,
        configured_device=None,
        connected=None,
    ):
        super().__init__()

        self.device = device
        self.configured_device = configured_device
        card_key = (
            configured_device.windows_device_id
            if configured_device is not None
            else device.windows_device_id
        )
        self.setProperty("cardColor", get_stable_card_color(card_key))
        self.setProperty(
            "deviceState",
            "configured" if configured_device is not None else "unconfigured",
        )
        self.setObjectName("usbDeviceCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        if configured_device is not None:
            self._setup_configured_card(
                layout,
                device,
                configured_device,
                connected,
            )
        else:
            self._setup_unconfigured_card(
                layout,
                device,
            )

    def _setup_configured_card(
        self,
        layout,
        device,
        configured_device,
        connected,
    ):
        header = QHBoxLayout()
        self.nickname_label = QLabel(
            configured_device.nickname
        )
        self.nickname_label.setObjectName("cardTitle")
        self.nickname_label.setWordWrap(True)

        device_name = QLabel(
            self._get_device_name(device)
        )
        device_name.setObjectName("mutedText")
        device_name.setWordWrap(True)

        status = QLabel("" if connected else "Disconnected")
        status.setObjectName("deviceStatus")
        status.setProperty(
            "connectionState",
            "connected" if connected else "disconnected",
        )
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if connected:
            set_connected_status_icon(status)
        else:
            status.setAccessibleName("Disconnected")

        header.addWidget(self.nickname_label, 1)
        header.addWidget(status)

        buttons = QHBoxLayout()

        edit_button = QPushButton()
        edit_button.setObjectName("editButton")
        edit_button.setToolTip("Edit device")
        edit_button.setAccessibleName("Edit device")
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

        delete_button = QPushButton()
        delete_button.setObjectName("dangerButton")
        delete_button.setToolTip("Delete device")
        delete_button.setAccessibleName("Delete device")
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

        edit_button.clicked.connect(
            self._edit_device
        )

        delete_button.clicked.connect(
            self._delete_device
        )

        buttons.addWidget(edit_button, 1)
        buttons.addWidget(delete_button, 1)
        layout.addLayout(header)
        layout.addWidget(device_name)
        layout.addStretch()
        layout.addLayout(buttons)

    def _setup_unconfigured_card(
        self,
        layout,
        device,
    ):
        name = QLabel(device.name)
        name.setObjectName("cardTitle")
        name.setWordWrap(True)

        id_label = QLabel("DEVICE ID")
        id_label.setObjectName("eyebrow")
        device_id = QLabel(
            device.windows_device_id
        )
        device_id.setObjectName("mutedText")
        device_id.setWordWrap(True)
        device_id.setToolTip(device.windows_device_id)
        device_id.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        nickname_input = QLineEdit()

        nickname_input.setPlaceholderText(
            "Enter a nickname"
        )

        add_button = QPushButton(
            "Add to My Devices"
        )
        add_button.setObjectName("primaryButton")

        add_button.clicked.connect(
            lambda: self._add_device(
                nickname_input
            )
        )

        layout.addWidget(name)
        layout.addWidget(id_label)
        layout.addWidget(device_id)
        layout.addStretch()
        layout.addWidget(nickname_input)
        layout.addWidget(add_button)

    def _add_device(self, nickname_input):
        nickname = nickname_input.text().strip()

        if not nickname:
            return

        self.add_device_requested.emit(
            self.device,
            nickname,
        )

    def _edit_device(self):
        nickname, accepted = QInputDialog.getText(
            self,
            "Edit Device",
            "Nickname:",
            QLineEdit.Normal,
            self.configured_device.nickname,
        )

        if not accepted:
            return

        nickname = nickname.strip()

        if not nickname:
            return

        self.configured_device.nickname = nickname

        self.edit_device_requested.emit(
            self.configured_device
        )

    def _delete_device(self):
        result = QMessageBox.question(
            self,
            "Delete Device",
            (
                f"Are you sure you want to delete "
                f"'{self.configured_device.nickname}'?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if result != QMessageBox.Yes:
            return

        self.delete_device_requested.emit(
            self.configured_device
        )

    def _get_device_name(self, device):
        return getattr(
            device,
            "name",
            device.windows_device_id,
        )

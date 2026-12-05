import uuid

from PySide6.QtCore import QSize, QTimer, Qt
from PySide6.QtGui import QPalette

from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.models.usb_device import ConfiguredUsbDevice
from app.ui.widgets.action_icons import create_action_icon
from app.ui.widgets.usb_device_card import UsbDeviceCard


class FindMyDevicePage(QWidget):

    def __init__(self, usb_service, devices_changed=None):
        super().__init__()

        self.usb_service = usb_service

        if devices_changed is not None:
            devices_changed.connect(self._refresh)

        self.detecting = False
        self.initial_device_ids = set()

        self.detect_button = None
        self.status_label = None
        self.detected_device_layout = None

        self.timer = QTimer(self)
        self.timer.setInterval(1000)  # To be not hardcoded at some point
        self.timer.timeout.connect(
            self._check_for_new_devices
        )

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.page_layout = layout
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        title = QLabel("Find My Device")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        mode_layout = QHBoxLayout()

        all_devices_button = QPushButton("All Devices")
        detect_button = QPushButton("Detect New Device")

        all_devices_button.clicked.connect(
            self._show_all_devices
        )

        detect_button.clicked.connect(
            self._show_detection
        )

        mode_layout.addWidget(all_devices_button)
        mode_layout.addWidget(detect_button)

        layout.addLayout(mode_layout)

        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(12)
        layout.addLayout(self.content_layout, 1)

        self._show_all_devices()

    # ------------------------------------------------------------------
    # All Devices
    # ------------------------------------------------------------------

    def _show_all_devices(self):
        self._stop_detection()
        self._clear_content()

        section_title = QLabel("Configurable Devices")
        section_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(section_title)

        device_container = QWidget()
        device_container.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        device_layout = QGridLayout(device_container)
        device_layout.setColumnStretch(0, 1)
        device_layout.setColumnStretch(1, 1)

        devices = self.usb_service.get_devices()
        configured_devices = (
            self.usb_service.get_configured_devices()
        )

        configured_devices_by_windows_id = {
            device.windows_device_id: device
            for device in configured_devices
        }

        unconfigured_devices = [
            device
            for device in devices
            if device.windows_device_id
            not in configured_devices_by_windows_id
        ]

        columns = 2

        if not unconfigured_devices:
            empty_message = (
                "No USB devices found."
                if not devices
                else "No unconfigured USB devices found."
            )
            device_layout.addWidget(
                QLabel(empty_message),
                0,
                0,
            )

        else:
            for index, device in enumerate(unconfigured_devices):

                row = index // columns
                column = index % columns
                device_layout.setRowStretch(row, 1)

                card = UsbDeviceCard(
                    device,
                    configured_device=None,
                    connected=True,
                )

                card.setSizePolicy(
                    QSizePolicy.Policy.Expanding,
                    QSizePolicy.Policy.Expanding,
                )

                card.add_device_requested.connect(
                    self._add_device
                )

                device_layout.addWidget(
                    card,
                    row,
                    column,
                )

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        scroll_area.setWidget(device_container)

        self.content_layout.addWidget(scroll_area, 1)

        refresh_button = QPushButton()
        refresh_button.setObjectName("refreshButton")
        refresh_button.setToolTip("Refresh devices")
        refresh_button.setAccessibleName("Refresh devices")
        refresh_button.setIconSize(QSize(18, 18))
        refresh_button.ensurePolished()
        refresh_button.setIcon(
            create_action_icon(
                "refresh",
                refresh_button.palette().color(
                    QPalette.ColorRole.ButtonText
                ),
            )
        )

        refresh_button.clicked.connect(
            self._show_all_devices
        )

        self.content_layout.addWidget(refresh_button)

    def _refresh(self):
        self._show_all_devices()

    # ------------------------------------------------------------------
    # Detect New Device
    # ------------------------------------------------------------------

    def _show_detection(self):
        self._stop_detection()
        self._clear_content()

        section_title = QLabel("Detect a device")
        section_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(section_title)

        detection_container = QWidget()

        detection_layout = QVBoxLayout(
            detection_container
        )

        detection_layout.addWidget(
            QLabel(
                "Connect the USB device you want to add.\n"
                "If it's already connected, disconnect it "
                'before selecting "Start Detecting".'
            )
        )

        self.detect_button = QPushButton(
            "Start Detecting"
        )

        self.detect_button.clicked.connect(
            self._toggle_detection
        )

        detection_layout.addWidget(
            self.detect_button
        )

        self.status_label = QLabel(
            "Status: Ready"
        )

        detection_layout.addWidget(
            self.status_label
        )

        self.detected_device_layout = QVBoxLayout()

        detection_layout.addLayout(
            self.detected_device_layout
        )

        detection_layout.addStretch()

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(
            detection_container
        )

        self.content_layout.addWidget(
            scroll_area
        )

    # ------------------------------------------------------------------
    # Detection
    # ------------------------------------------------------------------

    def _start_detection(self):
        # Take a fresh snapshot when detection starts.
        devices = self.usb_service.get_devices()

        self.initial_device_ids = {
            device.windows_device_id
            for device in devices
        }

        self.detecting = True

        self.status_label.setText(
            "Status: Waiting for device..."
        )

        self.detect_button.setText(
            "Stop Detecting"
        )

        self.timer.start()

    def _check_for_new_devices(self):
        if not self.detecting:
            return

        devices = self.usb_service.get_devices()

        for device in devices:

            if (
                device.windows_device_id
                not in self.initial_device_ids
            ):
                self._device_detected(device)
                return

    def _device_detected(self, device):
        self.timer.stop()
        self.detecting = False

        self.detect_button.setText(
            "Start Detecting"
        )

        self.status_label.setText(
            "Status: Device detected"
        )

        # A detected device is, by definition, not configured yet.
        card = UsbDeviceCard(
            device,
            configured_device=None,
            connected=True,
        )

        card.setFixedWidth(250)

        card.add_device_requested.connect(
            self._add_device
        )

        self.detected_device_layout.addWidget(
            card
        )

    def _stop_detection(self):
        self.timer.stop()

        self.detecting = False

        if self.detect_button is not None:
            self.detect_button.setText(
                "Start Detecting"
            )

        if self.status_label is not None:
            self.status_label.setText(
                "Status: Ready"
            )

    def _toggle_detection(self):
        if self.detecting:
            self._stop_detection()
        else:
            self._start_detection()

    # ------------------------------------------------------------------
    # UI Cleanup
    # ------------------------------------------------------------------

    def _clear_content(self):
        while self.content_layout.count():

            item = self.content_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.detect_button = None
        self.status_label = None
        self.detected_device_layout = None

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    def _add_device(self, device, nickname):
        configured_device = ConfiguredUsbDevice(
            id=str(uuid.uuid4()),
            windows_device_id=device.windows_device_id,
            nickname=nickname,
        )

        self.usb_service.add_device(
            configured_device
        )

        self._show_all_devices()

    def _edit_device(self, device):
        self.usb_service.update_device(device)
        self._show_all_devices()


    def _delete_device(self, device):
        self.usb_service.remove_device(device.id)
        self._show_all_devices()
from PySide6.QtWidgets import QPushButton, QScrollArea, QSizePolicy

from app.models.display import Display
from app.models.usb_device import ConfiguredUsbDevice, UsbDevice
from app.ui.widgets.display_card import DisplayCard
from app.ui.widgets.usb_device_card import UsbDeviceCard
from app.ui.pages.find_my_device import FindMyDevicePage
from app.ui.pages.my_devices import MyDevicesPage


class DisplayServiceStub:
    def __init__(self):
        self.brightness_calls = []

    def switch_input(self, display_id, input_id):
        pass

    def set_brightness(self, display_id, brightness):
        self.brightness_calls.append((display_id, brightness))

    def get_displays(self):
        return []


class UsbServiceStub:

    def __init__(self, devices=None, configured_devices=None):
        self.devices = devices or []
        self.configured_devices = configured_devices or []

    def get_devices(self):
        return self.devices

    def get_configured_devices(self):
        return self.configured_devices

    def remove_device(self, device_id):
        self.configured_devices = [
            device
            for device in self.configured_devices
            if device.id != device_id
        ]


def test_usb_device_cards_show_connection_and_configuration_state(qapp):
    connected_device = UsbDevice(
        windows_device_id="USB\\VID_1234&PID_5678",
        name="USB Hub",
    )
    configured_device = ConfiguredUsbDevice(
        id="device-1",
        windows_device_id=connected_device.windows_device_id,
        nickname="Desk Hub",
    )

    configured_card = UsbDeviceCard(
        connected_device,
        configured_device=configured_device,
        connected=True,
    )
    unconfigured_card = UsbDeviceCard(connected_device)

    assert configured_card.property("deviceState") == "configured"
    connected_status = configured_card.findChild(
        type(configured_card.nickname_label),
        "deviceStatus",
    )
    assert connected_status.text() == ""
    assert connected_status.pixmap().isNull() is False
    assert connected_status.accessibleName() == "Connected"
    assert connected_status.toolTip() == "Connected"
    disconnected_card = UsbDeviceCard(
        connected_device,
        configured_device=configured_device,
        connected=False,
    )
    disconnected_status = disconnected_card.findChild(
        type(configured_card.nickname_label),
        "deviceStatus",
    )
    assert disconnected_status.text() == "Disconnected"
    assert disconnected_status.pixmap().isNull()
    edit_button = configured_card.findChild(QPushButton, "editButton")
    delete_button = configured_card.findChild(QPushButton, "dangerButton")
    assert edit_button is not None
    assert edit_button.icon().isNull() is False
    assert edit_button.iconSize().width() > 0
    assert edit_button.accessibleName() == "Edit device"
    assert delete_button is not None
    assert delete_button.icon().isNull() is False
    assert delete_button.iconSize().width() > 0
    assert delete_button.accessibleName() == "Delete device"
    configured_card.resize(240, 180)
    configured_card.show()
    qapp.processEvents()
    assert edit_button.width() > 40
    assert delete_button.width() > 40
    assert configured_card.width() == 240
    configured_card.close()
    assert unconfigured_card.property("deviceState") == "unconfigured"
    assert configured_card.property("cardColor") in {
        "sky",
        "tangerine",
        "pink",
        "leaf",
        "turquoise",
    }


def test_my_devices_keeps_usb_cards_in_scrollable_content(qapp):
    devices = [
        UsbDevice(f"USB\\DEVICE_{index}", f"Device {index}")
        for index in range(3)
    ]
    configured_devices = [
        ConfiguredUsbDevice(
            str(index),
            device.windows_device_id,
            f"Device {index}",
        )
        for index, device in enumerate(devices)
    ]
    page = MyDevicesPage(
        DisplayServiceStub(),
        UsbServiceStub(devices, configured_devices),
    )
    qapp.processEvents()

    assert page.device_container.minimumWidth() >= (
        page.device_layout.sizeHint().width()
    )
    assert page.device_scroll_area.widgetResizable() is False


def test_my_devices_keeps_remaining_cards_visible_after_delete(qapp):
    devices = [
        UsbDevice(f"USB\\DEVICE_{index}", f"Device {index}")
        for index in range(3)
    ]
    configured_devices = [
        ConfiguredUsbDevice(
            str(index),
            device.windows_device_id,
            f"Device {index}",
        )
        for index, device in enumerate(devices)
    ]
    usb_service = UsbServiceStub(devices, configured_devices)
    page = MyDevicesPage(DisplayServiceStub(), usb_service)
    page.resize(800, 600)
    page.show()
    qapp.processEvents()

    page._delete_device(configured_devices[0])
    qapp.processEvents()

    remaining_cards = [
        page.device_layout.itemAt(index).widget()
        for index in range(page.device_layout.count())
        if page.device_layout.itemAt(index).widget() is not None
        and hasattr(
            page.device_layout.itemAt(index).widget(),
            "nickname_label",
        )
    ]
    assert [
        card.nickname_label.text()
        for card in remaining_cards
    ] == ["Device 1", "Device 2"]
    assert page.device_container.width() >= (
        page.device_layout.sizeHint().width()
    )


def test_find_device_keeps_usb_cards_in_scrollable_content(qapp):
    devices = [
        UsbDevice(f"USB\\DEVICE_{index}", f"Device {index}")
        for index in range(4)
    ]
    page = FindMyDevicePage(UsbServiceStub(devices))
    scroll_area = page.findChild(QScrollArea)
    container = scroll_area.widget()
    device_layout = container.layout()
    refresh_button = page.findChild(QPushButton, "refreshButton")

    assert refresh_button is not None
    assert refresh_button.text() == ""
    assert refresh_button.icon().isNull() is False
    assert refresh_button.accessibleName() == "Refresh devices"
    assert scroll_area.widgetResizable() is True
    assert device_layout.columnStretch(0) == 1
    assert device_layout.columnStretch(1) == 1
    assert max(
        device_layout.getItemPosition(index)[1]
        for index in range(device_layout.count())
    ) <= 1
    assert device_layout.itemAt(0).widget().sizePolicy().horizontalPolicy() == (
        QSizePolicy.Policy.Expanding
    )
    assert device_layout.itemAt(0).widget().sizePolicy().verticalPolicy() == (
        QSizePolicy.Policy.Expanding
    )
    assert device_layout.rowStretch(0) == 1
    assert page.content_layout.itemAt(
        page.content_layout.count() - 1
    ).widget() is refresh_button


def test_find_device_hides_configured_usb_devices(qapp):
    configured_device = UsbDevice("USB\\CONFIGURED", "Configured Device")
    unconfigured_device = UsbDevice("USB\\NEW", "New Device")
    configured = ConfiguredUsbDevice(
        "device-1",
        configured_device.windows_device_id,
        "Configured Device",
    )
    page = FindMyDevicePage(
        UsbServiceStub(
            [configured_device, unconfigured_device],
            [configured],
        )
    )
    device_layout = page.findChild(QScrollArea).widget().layout()

    cards = [
        device_layout.itemAt(index).widget()
        for index in range(device_layout.count())
        if isinstance(device_layout.itemAt(index).widget(), UsbDeviceCard)
    ]

    assert len(cards) == 1
    assert cards[0].device is unconfigured_device


def test_find_device_shows_empty_message_when_all_devices_are_configured(qapp):
    device = UsbDevice("USB\\CONFIGURED", "Configured Device")
    configured = ConfiguredUsbDevice(
        "device-1",
        device.windows_device_id,
        "Configured Device",
    )
    page = FindMyDevicePage(UsbServiceStub([device], [configured]))
    device_layout = page.findChild(QScrollArea).widget().layout()

    assert device_layout.itemAt(0).widget().text() == (
        "No unconfigured USB devices found."
    )


def test_display_card_disables_input_selector_when_no_inputs(qapp):
    display = Display(
        id="display-1",
        name="Main Display",
        windows_device_id="DISPLAY\\MONITOR",
        inputs=[],
    )

    card = DisplayCard(display, DisplayServiceStub())

    assert card.objectName() == "displayCard"
    assert card.status.text() == ""
    assert card.status.pixmap().isNull() is False
    assert card.status.accessibleName() == "Connected"
    assert card.status.toolTip() == "Connected"
    assert not card.input_selector.isEnabled()
    assert not card.brightness_slider.isEnabled()
    assert card.brightness_label.text() == "Brightness unavailable"


def test_display_card_controls_supported_display_brightness(qapp):
    display = Display(
        id="display-1",
        name="Main Display",
        windows_device_id="DISPLAY\\MONITOR",
        inputs=[],
        brightness=35,
    )

    display_service = DisplayServiceStub()
    card = DisplayCard(display, display_service)
    card.brightness_slider.setValue(52)

    assert card.brightness_slider.isEnabled()
    assert card.brightness_slider.minimum() == 0
    assert card.brightness_slider.maximum() == 100
    assert card.brightness_slider.value() == 52
    assert card.brightness_label.text() == "Brightness: 52%"
    assert display_service.brightness_calls == [("display-1", 52)]
    assert display.brightness == 52

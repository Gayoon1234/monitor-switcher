from app.events import EventHook
from app.models.config import ConfigKey
from app.models.usb_device import ConfiguredUsbDevice, UsbDevice
from app.services.usb_service import UsbService


class FakeUsbDeviceMonitor:
    def __init__(self, devices=None):
        self.devices = devices or []

    def get_devices(self):
        return list(self.devices)


class FakeUsbRepository:
    def __init__(self, devices=None):
        self.devices = list(devices or [])
        self.config_changed = EventHook()

    def get_config(self, key):
        assert key is ConfigKey.USB_DEVICES
        return list(self.devices)

    def add_config(self, key, device):
        assert key is ConfigKey.USB_DEVICES
        self.devices.append(device)

    def remove_config(self, key, device_id):
        assert key is ConfigKey.USB_DEVICES
        device_count = len(self.devices)
        self.devices = [
            device
            for device in self.devices
            if device.id != device_id
        ]
        return len(self.devices) != device_count

    def update_config(self, key, devices):
        assert key is ConfigKey.USB_DEVICES
        self.devices = list(devices)


def make_configured_device(
    *,
    device_id="device-1",
    windows_device_id="USB\\TEST",
    nickname="Test Device",
):
    return ConfiguredUsbDevice(
        id=device_id,
        windows_device_id=windows_device_id,
        nickname=nickname,
    )


def test_usb_service_delegates_connected_device_lookup():
    devices = [UsbDevice("USB\\TEST", "Test Device")]
    service = UsbService(FakeUsbDeviceMonitor(devices), FakeUsbRepository())

    assert service.get_devices() == devices


def test_usb_service_add_remove_and_update_configured_devices():
    first = make_configured_device()
    second = make_configured_device(
        device_id="device-2",
        windows_device_id="USB\\SECOND",
        nickname="Second Device",
    )
    repository = FakeUsbRepository([first])
    service = UsbService(FakeUsbDeviceMonitor(), repository)

    service.add_device(second)
    assert service.get_configured_devices() == [first, second]

    assert service.remove_device("device-1") is None
    assert service.get_configured_devices() == [second]

    updated = make_configured_device(
        device_id="device-2",
        nickname="Renamed Device",
    )
    service.update_device(updated)
    assert service.get_configured_devices() == [updated]


def test_usb_service_update_device_without_matching_id_persists_originals():
    devices = [make_configured_device()]
    repository = FakeUsbRepository(devices)
    service = UsbService(FakeUsbDeviceMonitor(), repository)

    service.update_device(
        make_configured_device(
            device_id="missing",
            nickname="Missing",
        )
    )

    assert repository.devices == devices


def test_usb_service_config_changes_emit_only_for_usb_devices():
    repository = FakeUsbRepository()
    service = UsbService(FakeUsbDeviceMonitor(), repository)
    changes = []
    service.devices_changed.subscribe(changes.append)

    repository.config_changed.emit(ConfigKey.DISPLAYS)
    repository.config_changed.emit(ConfigKey.USB_DEVICES)

    assert changes == [None]

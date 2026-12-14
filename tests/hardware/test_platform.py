import sys
from types import ModuleType

import pytest

import app.hardware.platform as platform_module
from app.hardware.platform import (
    UnsupportedPlatformError,
    create_display_controller,
    create_usb_monitor,
)


def test_create_hardware_uses_windows_implementations(monkeypatch):
    display_module = ModuleType("app.hardware.windows_display")
    usb_module = ModuleType("app.hardware.windows_usb")

    class FakeWindowsDisplayController:
        pass

    class FakeWindowsUsbDeviceMonitor:
        pass

    display_module.WindowsDisplayController = FakeWindowsDisplayController
    usb_module.WindowsUsbDeviceMonitor = FakeWindowsUsbDeviceMonitor

    monkeypatch.setitem(
        sys.modules,
        "app.hardware.windows_display",
        display_module,
    )
    monkeypatch.setitem(
        sys.modules,
        "app.hardware.windows_usb",
        usb_module,
    )

    display_controller, display_discovery = create_display_controller("win32")
    usb_monitor = create_usb_monitor("win32")

    assert isinstance(display_controller, FakeWindowsDisplayController)
    assert display_discovery is display_controller
    assert isinstance(usb_monitor, FakeWindowsUsbDeviceMonitor)


@pytest.mark.parametrize(
    "factory",
    [
        create_display_controller,
        create_usb_monitor,
    ],
)
def test_create_hardware_rejects_unsupported_platform(factory):
    with pytest.raises(
        UnsupportedPlatformError,
        match="No .* hardware implementation",
    ):
        factory("linux")


def test_factory_uses_detected_platform(monkeypatch):
    monkeypatch.setattr(
        platform_module,
        "get_platform_name",
        lambda: "linux",
    )

    with pytest.raises(UnsupportedPlatformError):
        create_usb_monitor()

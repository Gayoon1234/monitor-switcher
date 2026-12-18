import sys

from app.hardware.display import DisplayController, DisplayDiscovery
from app.hardware.usb import UsbDeviceMonitor


class UnsupportedPlatformError(RuntimeError):
    pass


def get_platform_name() -> str:
    return sys.platform


def create_display_controller(
    platform_name: str | None = None,
) -> tuple[DisplayController, DisplayDiscovery]:
    platform_name = platform_name or get_platform_name()

    if platform_name == "win32":
        from app.hardware.windows_display import WindowsDisplayController

        controller = WindowsDisplayController()
        return controller, controller

    raise UnsupportedPlatformError(
        f"No display hardware implementation is available for {platform_name}"
    )


def create_usb_monitor(
    platform_name: str | None = None,
) -> UsbDeviceMonitor:
    platform_name = platform_name or get_platform_name()

    if platform_name == "win32":
        from app.hardware.windows_usb import WindowsUsbDeviceMonitor

        return WindowsUsbDeviceMonitor()

    raise UnsupportedPlatformError(
        f"No USB hardware implementation is available for {platform_name}"
    )

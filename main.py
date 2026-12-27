import logging
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.adapters.qt.usb_monitor_adapter import QtUsbMonitorAdapter
from app.hardware.platform import (
    create_display_controller,
    create_usb_monitor,
)
from app.services.activity_repository import ActivityRepository
from app.services.automation_service import AutomationService
from app.services.config_repository import ConfigRepository
from app.models.config import ConfigKey
from app.services.display_service import DisplayService
from app.services.theme_service import ThemeService
from app.services.usb_monitor_service import UsbMonitorService
from app.services.usb_service import UsbService
from app.ui.main_window import MainWindow


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


def resource_path(relative_path: str) -> Path:
    bundle_directory = Path(
        getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    )
    return bundle_directory / relative_path


def main() -> int:
    app = QApplication(sys.argv)
    icon_path = resource_path("assets/monitor-switcher.ico")
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))

    repository = ConfigRepository()
    settings = repository.get_config(ConfigKey.SETTINGS)
    theme_path = (
        resource_path("theme.json")
        if getattr(sys, "frozen", False)
        else Path("theme.json")
    )
    theme_service = ThemeService(str(theme_path))
    theme_service.set_active_theme(settings.active_theme)
    app.setStyleSheet(theme_service.get_stylesheet())

    display_controller, display_discovery = create_display_controller()
    usb_monitor = create_usb_monitor()

    display_service = DisplayService(
        display_controller=display_controller,
        display_discovery=display_discovery,
        repository=repository,
    )

    activity_repository = ActivityRepository()
    usb_service = UsbService(
        device_monitor=usb_monitor,
        repository=repository,
    )

    automation_service = AutomationService(
        display_service=display_service,
        activity_repository=activity_repository,
        config_repository=repository,
    )

    usb_monitor_service = UsbMonitorService()
    usb_monitor_service.device_events.subscribe(
        automation_service.handle_device_event
    )
    usb_monitor_adapter = QtUsbMonitorAdapter(
        device_monitor=usb_monitor,
        monitor_service=usb_monitor_service,
        parent=app,
    )

    if settings.usb_monitor_enabled:
        usb_monitor_adapter.start(settings.usb_monitor_interval_ms)

    window = MainWindow(
        display_service=display_service,
        usb_service=usb_service,
        repository=repository,
        automation_service=automation_service,
        theme_service=theme_service,
        usb_monitor_adapter=usb_monitor_adapter,
    )
    window.show()

    logger.info("Monitor Switcher started")
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
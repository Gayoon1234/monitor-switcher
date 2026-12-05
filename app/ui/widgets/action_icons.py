from typing import Literal

import qtawesome as qta
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon
from PySide6.QtWidgets import QLabel


_ICON_NAMES = {
    "edit": "fa5s.pencil-alt",
    "delete": "fa5s.trash",
    "link": "fa5s.link",
    "toggle_on": "fa5s.toggle-on",
    "toggle_off": "fa5s.toggle-off",
    "arrow_left": "fa5s.arrow-left",
    "arrow_right": "fa5s.arrow-right",
    "refresh": "fa5s.sync-alt",
    "check": "fa5s.check",
    "times": "fa5s.times",
}


def create_action_icon(
    name: Literal[
        "edit",
        "delete",
        "link",
        "toggle_on",
        "toggle_off",
        "arrow_left",
        "arrow_right",
        "refresh",
        "check",
        "times",
    ],
    color: QColor,
) -> QIcon:
    icon = qta.icon(_ICON_NAMES[name], color=color)
    return QIcon(icon.pixmap(QSize(48, 48)))


def set_connected_status_icon(label: QLabel) -> None:
    label.setText("")
    label.setAccessibleName("Connected")
    label.setToolTip("Connected")
    label.ensurePolished()
    label.setPixmap(
        create_action_icon(
            "link",
            label.palette().color(label.foregroundRole()),
        ).pixmap(QSize(16, 16))
    )


def set_automation_status_icon(label: QLabel, enabled: bool) -> None:
    status_text = "Enabled" if enabled else "Disabled"
    icon_name = "toggle_on" if enabled else "toggle_off"
    label.setText("")
    label.setAccessibleName(status_text)
    label.setToolTip(status_text)
    label.ensurePolished()
    label.setPixmap(
        create_action_icon(
            icon_name,
            label.palette().color(label.foregroundRole()),
        ).pixmap(QSize(26, 16))
    )


def set_activity_result_icon(label: QLabel, success: bool) -> None:
    result_text = "Succeeded" if success else "Failed"
    icon_name = "check" if success else "times"
    label.setText("")
    label.setAccessibleName(result_text)
    label.setToolTip(result_text)
    label.ensurePolished()
    label.setPixmap(
        create_action_icon(
            icon_name,
            label.palette().color(label.foregroundRole()),
        ).pixmap(QSize(16, 16))
    )

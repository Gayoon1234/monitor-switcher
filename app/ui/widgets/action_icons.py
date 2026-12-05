from typing import Literal

import qtawesome as qta
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon
from PySide6.QtWidgets import QLabel


_ICON_NAMES = {
    "edit": "fa5s.pencil-alt",
    "delete": "fa5s.trash",
    "link": "fa5s.link",
}


def create_action_icon(
    name: Literal["edit", "delete", "link"],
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

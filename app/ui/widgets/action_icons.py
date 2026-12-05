from typing import Literal

import qtawesome as qta
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon


_ICON_NAMES = {
    "edit": "fa5s.pencil-alt",
    "delete": "fa5s.trash",
}


def create_action_icon(name: Literal["edit", "delete"], color: QColor) -> QIcon:
    icon = qta.icon(_ICON_NAMES[name], color=color)
    return QIcon(icon.pixmap(QSize(48, 48)))

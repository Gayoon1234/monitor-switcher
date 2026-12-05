import json
import re
import hashlib
from pathlib import Path


CARD_COLOR_NAMES = (
    "sky",
    "tangerine",
    "pink",
    "leaf",
    "turquoise",
)


def get_stable_card_color(value: object) -> str:
    key = str(value or "")
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return CARD_COLOR_NAMES[int.from_bytes(digest[:4], "big") % len(CARD_COLOR_NAMES)]


class ThemeService:
    DEFAULT_THEMES = {
        "dark": {
            "background": "#1e1e1e",
            "surface": "#252526",
            "surface_alt": "#333333",
            "text": "#f1f1f1",
            "muted_text": "#b0b0b0",
            "primary": "#4c8dff",
            "primary_text": "#ffffff",
            "border": "#3c3c3c",
            "configured_background": "#29432f",
            "configured_border": "#4f7d59",
            "unconfigured_background": "#4a4328",
            "unconfigured_border": "#8a7a3a",
            "device_connected_background": "#29432f",
            "device_connected_border": "#4f7d59",
            "device_disconnected_background": "#4a4328",
            "device_disconnected_border": "#8a7a3a",
            "activity_success_background": "#29432f",
            "activity_success_border": "#4f7d59",
            "activity_failed_background": "#4a4328",
            "activity_failed_border": "#8a7a3a",
            "danger_background": "#b42318",
            "danger_hover_background": "#912018",
            "danger_text": "#ffffff",
            "card_sky": "#83C9FF",
            "card_tangerine": "#FFAD75",
            "card_pink": "#FF91B5",
            "card_leaf": "#9DDB69",
            "card_turquoise": "#63D3C1",
        },
    }
    DEFAULT_COLORS = DEFAULT_THEMES["dark"]
    COLOR_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")

    def __init__(self, path: str = "theme.json"):
        self.path = Path(path)
        self.themes = {
            name: colors.copy()
            for name, colors in self.DEFAULT_THEMES.items()
        }
        self.active_theme = "dark"
        if self.path.exists():
            self._load_theme_file()

    def get_color(self, name: str) -> str:
        try:
            return self.themes[self.active_theme][name]
        except KeyError as error:
            raise KeyError(f"Unknown theme color: {name}") from error

    def get_colors(self) -> dict[str, str]:
        return self.themes[self.active_theme].copy()

    def get_theme_names(self) -> list[str]:
        return list(self.themes)

    def get_active_theme(self) -> str:
        return self.active_theme

    def set_active_theme(self, name: str) -> None:
        if name not in self.themes:
            raise ValueError(f"Unknown theme: {name}")

        self.active_theme = name

    def get_stylesheet(self) -> str:
        colors = self.themes[self.active_theme]

        return f"""
            QWidget {{
                background-color: {colors["background"]};
                color: {colors["text"]};
            }}
            QLabel {{
                background-color: transparent;
            }}
            QMainWindow, QStackedWidget, QScrollArea,
            QWidget#activityList, QWidget#myDevicesScrollArea,
            QWidget#automationsScrollArea {{
                background-color: {colors["background"]};
            }}
            QLabel#pageTitle {{
                font-size: 26px;
                font-weight: 700;
            }}
            QLabel#sectionTitle, QLabel#cardTitle {{
                font-size: 16px;
                font-weight: 700;
            }}
            QLabel#mutedText, QLabel#eyebrow {{
                color: {colors["muted_text"]};
            }}
            QLabel#eyebrow {{
                font-size: 10px;
                font-weight: 700;
            }}
            QLabel#deviceStatus {{
                background-color: {colors["device_connected_background"]};
                border: 1px solid {colors["device_connected_border"]};
                border-radius: 9px;
                padding: 3px 8px;
                font-size: 11px;
                font-weight: 700;
            }}
            QLabel#deviceStatus[connectionState="disconnected"] {{
                background-color: {colors["device_disconnected_background"]};
                border-color: {colors["device_disconnected_border"]};
            }}
            QLabel#activityStatus {{
                background-color: {colors["activity_success_background"]};
                border: 1px solid {colors["activity_success_border"]};
                border-radius: 9px;
                padding: 3px 8px;
                font-size: 11px;
                font-weight: 700;
            }}
            QLabel#activityStatus[eventState="failed"] {{
                background-color: {colors["activity_failed_background"]};
                border-color: {colors["activity_failed_border"]};
            }}
            QLabel#activityTime {{
                font-size: 14px;
                font-weight: 700;
            }}
            QLabel#activityType {{
                font-size: 12px;
                font-weight: 700;
            }}
            QLabel#activityMessage {{
                font-size: 13px;
            }}
            QLabel#activitySummary {{
                color: {colors["muted_text"]};
                background-color: {colors["surface"]};
                border: 1px solid {colors["border"]};
                border-radius: 10px;
                padding: 7px 10px;
            }}
            QLabel#automationSummary {{
                color: {colors["muted_text"]};
                font-size: 12px;
            }}
            QLabel#automationStep {{
                background-color: {colors["surface_alt"]};
                border-radius: 6px;
                padding: 9px 11px;
            }}
            QLabel#automationStatus {{
                background-color: {colors["configured_background"]};
                border: 1px solid {colors["configured_border"]};
                border-radius: 10px;
                padding: 4px 9px;
                font-size: 11px;
                font-weight: 700;
            }}
            QLabel#automationStatus[automationState="disabled"] {{
                background-color: {colors["surface_alt"]};
                border-color: {colors["border"]};
                color: {colors["muted_text"]};
            }}
            QLabel#emptyState {{
                color: {colors["muted_text"]};
                background-color: {colors["surface"]};
                border: 1px dashed {colors["border"]};
                border-radius: 8px;
                padding: 28px;
            }}
            QFrame#displayCard, QFrame#activityItem,
            QFrame#automationCard, QFrame#settingsSectionCard,
            QWidget#actionEditorCard {{
                background-color: {colors["surface"]};
                border: 1px solid {colors["border"]};
                border-radius: 10px;
            }}
            QFrame#displayCard[cardColor="sky"],
            QFrame#settingsSectionCard[cardColor="sky"],
            QFrame#activityItem[cardColor="sky"],
            UsbDeviceCard[cardColor="sky"] {{
                background-color: {colors["card_sky"]};
            }}
            QFrame#displayCard[cardColor="tangerine"],
            QFrame#automationCard[cardColor="tangerine"],
            QFrame#settingsSectionCard[cardColor="tangerine"],
            QFrame#activityItem[cardColor="tangerine"],
            UsbDeviceCard[cardColor="tangerine"] {{
                background-color: {colors["card_tangerine"]};
            }}
            QFrame#automationCard[cardColor="pink"],
            QFrame#settingsSectionCard[cardColor="pink"],
            QFrame#activityItem[cardColor="pink"],
            UsbDeviceCard[cardColor="pink"] {{
                background-color: {colors["card_pink"]};
            }}
            QFrame#automationCard[cardColor="leaf"],
            QFrame#settingsSectionCard[cardColor="leaf"],
            QFrame#activityItem[cardColor="leaf"],
            UsbDeviceCard[cardColor="leaf"] {{
                background-color: {colors["card_leaf"]};
            }}
            QFrame#automationCard[cardColor="turquoise"],
            QFrame#displayCard[cardColor="turquoise"],
            QFrame#settingsSectionCard[cardColor="turquoise"],
            QFrame#activityItem[cardColor="turquoise"],
            UsbDeviceCard[cardColor="turquoise"] {{
                background-color: {colors["card_turquoise"]};
            }}
            QFrame#displayCard, QFrame#usbDeviceCard,
            QFrame#automationCard, QFrame#activityItem,
            QFrame#settingsSectionCard, QWidget#actionEditorCard {{
                border: 1px solid {colors["border"]};
                border-radius: 10px;
            }}
            QFrame#automationCard {{
                border-radius: 12px;
            }}
            QFrame#activityItem[eventState="success"] {{
                border-left: 3px solid {colors["activity_success_border"]};
            }}
            QFrame#activityItem[eventState="failed"] {{
                border-left: 3px solid {colors["activity_failed_border"]};
            }}
            QListWidget {{
                background-color: {colors["surface"]};
                border: 1px solid {colors["border"]};
                outline: none;
            }}
            QListWidget#navigationSidebar {{
                background-color: {colors["surface"]};
                border: 1px solid {colors["border"]};
                border-radius: 8px;
                padding: 6px 2px;
            }}
            QListWidget#qt_scrollarea_vcontainer {{
                border: none;
            }}
            QListWidget::item {{
                min-height: 24px;
                padding: 9px 10px;
                margin: 3px 5px;
                border: 1px solid transparent;
                border-radius: 6px;
            }}
            QListWidget::item:hover {{
                background-color: {colors["surface_alt"]};
                border-color: {colors["border"]};
            }}
            QListWidget::item:selected {{
                background-color: {colors["primary"]};
                color: {colors["primary_text"]};
                border: 1px solid {colors["border"]};
                border-radius: 6px;
            }}
            QListWidget::item:selected:focus {{
                border: 2px solid {colors["text"]};
            }}
            QScrollBar:vertical {{
                background-color: {colors["surface"]};
                width: 10px;
                margin: 0;
                border: 1px solid {colors["border"]};
            }}
            QScrollBar::handle:vertical {{
                background-color: {colors["surface_alt"]};
                min-height: 24px;
                border-radius: 4px;
                border: 1px solid {colors["border"]};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
                border: none;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: transparent;
            }}
            QScrollBar:horizontal {{
                background-color: {colors["surface"]};
                height: 10px;
                margin: 0;
                border: 1px solid {colors["border"]};
            }}
            QScrollBar::handle:horizontal {{
                background-color: {colors["surface_alt"]};
                min-width: 24px;
                border-radius: 4px;
                border: 1px solid {colors["border"]};
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0;
                border: none;
            }}
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
                background: transparent;
            }}
            QPushButton, QLineEdit, QComboBox, QSpinBox {{
                background-color: {colors["surface"]};
                border: 1px solid {colors["border"]};
                border-radius: 4px;
                padding: 5px;
            }}
            QPushButton:hover {{
                border-color: {colors["primary"]};
            }}
            QPushButton:pressed {{
                background-color: {colors["surface_alt"]};
            }}
            QPushButton:disabled, QLineEdit:disabled, QComboBox:disabled,
            QSpinBox:disabled {{
                color: {colors["muted_text"]};
                background-color: {colors["surface_alt"]};
                border-color: {colors["muted_text"]};
            }}
            QPushButton:focus, QLineEdit:focus, QComboBox:focus,
            QSpinBox:focus {{
                border: 2px solid {colors["text"]};
            }}
            QPushButton#primaryButton {{
                background-color: {colors["primary"]};
                color: {colors["primary_text"]};
                border-color: {colors["border"]};
                font-weight: 700;
            }}
            QPushButton#primaryButton:hover {{
                background-color: {colors["device_connected_background"]};
                color: {colors["text"]};
                border-color: {colors["border"]};
            }}
            QPushButton#secondaryButton {{
                background-color: {colors["surface_alt"]};
                font-weight: 600;
            }}
            QPushButton#dangerButton {{
                background-color: {colors["danger_background"]};
                color: {colors["danger_text"]};
                border-color: {colors["border"]};
                font-weight: 600;
            }}
            QPushButton#dangerButton:hover {{
                background-color: {colors["danger_hover_background"]};
                border-color: {colors["border"]};
            }}
            QLineEdit::placeholder {{
                color: {colors["muted_text"]};
            }}
            QComboBox::drop-down, QSpinBox::drop-down {{
                width: 18px;
                border-left: 1px solid {colors["border"]};
            }}
            QAbstractItemView {{
                background-color: {colors["surface"]};
                color: {colors["text"]};
                border: 1px solid {colors["border"]};
                selection-background-color: {colors["primary"]};
                selection-color: {colors["primary_text"]};
            }}
            QToolTip {{
                background-color: {colors["surface_alt"]};
                color: {colors["text"]};
                border: 1px solid {colors["border"]};
                padding: 4px;
            }}
            QDialog {{
                background-color: {colors["background"]};
                border: 1px solid {colors["border"]};
            }}
            QMessageBox {{
                background-color: {colors["background"]};
            }}
            QMessageBox QPushButton {{
                min-width: 72px;
            }}
        """

    def _load_theme_file(self) -> None:
        with self.path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Theme file must contain a JSON object.")

        if "themes" in data:
            self._load_themes(data["themes"])
            return

        self.themes["dark"] = self._merge_colors(
            self.DEFAULT_COLORS,
            data.get("colors", {}),
        )

    def _load_themes(self, themes: object) -> None:
        if not isinstance(themes, dict) or not themes:
            raise ValueError("Theme 'themes' must be a non-empty JSON object.")

        for name, palette in themes.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Theme names must be non-empty strings.")

            defaults = self.themes.get(name, self.DEFAULT_COLORS)
            self.themes[name] = self._merge_colors(defaults, palette)

    def _merge_colors(
        self,
        defaults: dict[str, str],
        overrides: object,
    ) -> dict[str, str]:
        if not isinstance(overrides, dict):
            raise ValueError("Theme colors must be a JSON object.")

        unknown_colors = overrides.keys() - defaults.keys()
        if unknown_colors:
            names = ", ".join(sorted(unknown_colors))
            raise ValueError(f"Unknown theme color(s): {names}")

        colors = defaults.copy()
        for name, value in overrides.items():
            if (
                not isinstance(value, str)
                or self.COLOR_PATTERN.fullmatch(value) is None
            ):
                raise ValueError(
                    f"Theme color '{name}' must be a six-digit hex color."
                )
            colors[name] = value

        return colors

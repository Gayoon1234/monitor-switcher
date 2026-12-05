import hashlib
import json
import re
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
    index = int.from_bytes(digest[:4], "big") % len(CARD_COLOR_NAMES)
    return CARD_COLOR_NAMES[index]


class ThemeService:
    DEFAULT_THEMES = {
        "dark": {
            "surfaces": {
                "background": "#1e1e1e",
                "surface": "#252526",
                "surface_alt": "#333333",
            },
            "text": {
                "primary": "#f1f1f1",
                "muted": "#b0b0b0",
            },
            "border": "#3c3c3c",
            "actions": {
                "primary": "#4c8dff",
                "primary_text": "#ffffff",
                "danger": {
                    "background": "#b42318",
                    "hover": "#912018",
                    "text": "#ffffff",
                },
            },
            "status": {
                "positive": {
                    "background": "#29432f",
                    "border": "#4f7d59",
                },
                "negative": {
                    "background": "#4a4328",
                    "border": "#8a7a3a",
                },
                "activity_success": "positive",
                "activity_failed": "negative",
            },
        },
    }
    COLOR_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")
    NESTED_THEME_KEYS = {
        "surfaces",
        "text",
        "actions",
        "border",
        "status",
        "cards",
    }

    def __init__(self, path: str = "theme.json"):
        self.path = Path(path)
        default_colors, _ = self._expand_nested_palette(
            self.DEFAULT_THEMES["dark"]
        )
        self.default_colors = default_colors
        self.themes = {"dark": default_colors.copy()}
        self.card_palettes = {"dark": []}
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

        stylesheet = f"""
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
        card_rules = [
            (
                f'QFrame#displayCard[cardColor="{name}"], '
                f'QFrame#usbDeviceCard[cardColor="{name}"], '
                f'QFrame#automationCard[cardColor="{name}"], '
                f'QFrame#activityItem[cardColor="{name}"], '
                f'QFrame#settingsSectionCard[cardColor="{name}"] '
                f'{{ background-color: {color}; }}'
            )
            for name, color in zip(
                CARD_COLOR_NAMES,
                self.card_palettes[self.active_theme],
            )
        ]
        return stylesheet + "\n" + "\n".join(card_rules)

    def _load_theme_file(self) -> None:
        with self.path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Theme file must contain a JSON object.")

        unknown_fields = data.keys() - {"themes"}
        if unknown_fields:
            names = ", ".join(sorted(unknown_fields))
            raise ValueError(f"Unknown theme file field(s): {names}")
        if "themes" not in data:
            raise ValueError("Theme file must contain a 'themes' object.")
        self._load_themes(data["themes"])

    def _load_themes(self, themes: object) -> None:
        if not isinstance(themes, dict) or not themes:
            raise ValueError("Theme 'themes' must be a non-empty JSON object.")

        for name, palette in themes.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Theme names must be non-empty strings.")

            defaults = self.themes.get(name, self.default_colors)
            color_overrides, card_palette = self._expand_nested_palette(
                palette
            )
            self.themes[name] = self._merge_colors(
                defaults,
                color_overrides,
            )
            self.card_palettes[name] = card_palette

    def _expand_nested_palette(
        self,
        palette: dict,
    ) -> tuple[dict[str, str], list[str]]:
        if not isinstance(palette, dict):
            raise ValueError("Theme palette must be a JSON object.")

        allowed_groups = self.NESTED_THEME_KEYS
        unknown_groups = palette.keys() - allowed_groups
        if unknown_groups:
            names = ", ".join(sorted(unknown_groups))
            raise ValueError(f"Unknown theme group(s): {names}")

        color_overrides = {}
        group_fields = {
            "surfaces": {
                "background": "background",
                "surface": "surface",
                "surface_alt": "surface_alt",
            },
            "text": {
                "primary": "text",
                "muted": "muted_text",
            },
            "actions": {
                "primary": "primary",
                "primary_text": "primary_text",
            },
            "danger": {
                "background": "danger_background",
                "hover": "danger_hover_background",
                "text": "danger_text",
            },
        }

        for group, fields in group_fields.items():
            if group == "danger":
                continue
            values = palette.get(group, {})
            if not isinstance(values, dict):
                raise ValueError(f"Theme group '{group}' must be an object.")
            unknown_fields = values.keys() - fields.keys()
            if group == "actions":
                unknown_fields -= {"danger"}
            if unknown_fields:
                names = ", ".join(sorted(unknown_fields))
                raise ValueError(
                    f"Unknown theme color(s) in '{group}': {names}"
                )
            color_overrides.update(
                {
                    fields[key]: value
                    for key, value in values.items()
                    if key in fields
                }
            )

        actions = palette.get("actions", {})
        if not isinstance(actions, dict):
            raise ValueError("Theme group 'actions' must be an object.")
        unknown_actions = actions.keys() - {"primary", "primary_text", "danger"}
        if unknown_actions:
            names = ", ".join(sorted(unknown_actions))
            raise ValueError(f"Unknown action token(s): {names}")
        danger = actions.get("danger", {})
        if not isinstance(danger, dict):
            raise ValueError("Theme action 'danger' must be an object.")
        unknown_danger = danger.keys() - group_fields["danger"].keys()
        if unknown_danger:
            names = ", ".join(sorted(unknown_danger))
            raise ValueError(f"Unknown danger token(s): {names}")
        color_overrides.update(
            {
                group_fields["danger"][key]: value
                for key, value in danger.items()
            }
        )

        if "border" in palette:
            color_overrides["border"] = palette["border"]

        status = palette.get("status", {})
        if not isinstance(status, dict):
            raise ValueError("Theme group 'status' must be an object.")
        allowed_status = {
            "positive",
            "negative",
            "activity_success",
            "activity_failed",
        }
        unknown_status = status.keys() - allowed_status
        if unknown_status:
            names = ", ".join(sorted(unknown_status))
            raise ValueError(f"Unknown status token(s): {names}")

        semantic_statuses = {
            "positive": (
                "configured_background",
                "configured_border",
                "device_connected_background",
                "device_connected_border",
            ),
            "negative": (
                "unconfigured_background",
                "unconfigured_border",
                "device_disconnected_background",
                "device_disconnected_border",
            ),
            "activity_success": (
                "activity_success_background",
                "activity_success_border",
            ),
            "activity_failed": (
                "activity_failed_background",
                "activity_failed_border",
            ),
        }
        for status_name, flat_names in semantic_statuses.items():
            status_value = status.get(status_name)
            if status_value is None:
                continue
            if isinstance(status_value, str):
                if status_value not in {"positive", "negative"}:
                    raise ValueError(
                        f"Unknown status reference: {status_value}"
                    )
                source_value = status.get(status_value)
                if not isinstance(source_value, dict):
                    raise ValueError(
                        f"Status reference '{status_value}' must refer "
                        "to an object."
                    )
                status_value = source_value
            if not isinstance(status_value, dict):
                raise ValueError(
                    f"Theme status '{status_name}' must be an object "
                    "or status reference."
                )
            allowed_fields = {"background", "border"}
            unknown_fields = status_value.keys() - allowed_fields
            if unknown_fields:
                names = ", ".join(sorted(unknown_fields))
                raise ValueError(
                    f"Unknown color(s) in status '{status_name}': {names}"
                )
            if len(flat_names) == 4:
                mapping = dict(
                    zip(
                        flat_names,
                        (
                            status_value.get("background"),
                            status_value.get("border"),
                            status_value.get("background"),
                            status_value.get("border"),
                        ),
                    )
                )
            else:
                mapping = {
                    flat_names[0]: status_value.get("background"),
                    flat_names[1]: status_value.get("border"),
                }
            color_overrides.update(
                {key: value for key, value in mapping.items() if value is not None}
            )

        cards = palette.get("cards", [])
        if not isinstance(cards, list):
            raise ValueError("Theme 'cards' must be an array of colors.")
        if cards and len(cards) != len(CARD_COLOR_NAMES):
            raise ValueError(
                f"Theme 'cards' must contain {len(CARD_COLOR_NAMES)} colors."
            )
        for index, value in enumerate(cards):
            self._validate_color(f"cards[{index}]", value)

        for name, value in color_overrides.items():
            self._validate_color(name, value)
        return color_overrides, cards.copy()

    def _validate_color(self, name: str, value: object) -> None:
        if (
            not isinstance(value, str)
            or self.COLOR_PATTERN.fullmatch(value) is None
        ):
            raise ValueError(
                f"Theme color '{name}' must be a six-digit hex color."
            )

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
            self._validate_color(name, value)
            colors[name] = value

        return colors

import json
from pathlib import Path

import pytest

from app.services.theme_service import ThemeService, get_stable_card_color


THEME_FILE = Path(__file__).parents[2] / "theme.json"


def read_default_theme():
    return json.loads(THEME_FILE.read_text(encoding="utf-8"))


def write_theme_file(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_loads_theme_colors_from_json(tmp_path):
    data = read_default_theme()
    data["active_theme"] = "harlequin"
    data["themes"]["dark"]["primary"] = "#123456"
    path = tmp_path / "theme.json"
    write_theme_file(path, data)

    service = ThemeService(str(path))

    assert service.get_theme_names() == ["dark", "hacker", "harlequin"]
    assert service.get_active_theme() == "dark"
    assert service.get_color("primary") == "#123456"
    assert "background-color: #123456" in service.get_stylesheet()


def test_uses_dark_defaults_when_theme_file_does_not_exist(tmp_path):
    path = tmp_path / "missing.json"

    service = ThemeService(str(path))

    assert service.get_theme_names() == ["dark"]
    assert service.get_color("background") == "#1e1e1e"
    assert service.get_color("text") == "#f1f1f1"


@pytest.mark.parametrize(
    "theme_data",
    [
        [],
        {"themes": []},
        {"themes": {"dark": []}},
        {"themes": {"dark": {"primary": "blue"}}},
        {
            "themes": {
                "dark": {
                    **read_default_theme()["themes"]["dark"],
                    "unknown": "#123456",
                }
            }
        },
    ],
)
def test_rejects_invalid_theme_data(tmp_path, theme_data):
    path = tmp_path / "theme.json"
    write_theme_file(path, theme_data)

    with pytest.raises(ValueError):
        ThemeService(str(path))


def test_get_color_rejects_unknown_name():
    service = ThemeService(str(THEME_FILE))

    with pytest.raises(KeyError, match="Unknown theme color"):
        service.get_color("unknown")


def test_theme_change_does_not_write_to_theme_json(tmp_path):
    data = read_default_theme()
    path = tmp_path / "theme.json"
    write_theme_file(path, data)
    service = ThemeService(str(path))

    service.set_active_theme("hacker")

    saved_theme = json.loads(path.read_text(encoding="utf-8"))
    assert service.get_active_theme() == "hacker"
    assert service.get_color("primary") == "#00ff41"
    assert "active_theme" not in saved_theme
    assert "hacker" in saved_theme["themes"]
    reloaded_service = ThemeService(str(path))
    assert reloaded_service.get_active_theme() == "dark"


def test_rejects_unknown_theme_name():
    service = ThemeService(str(THEME_FILE))

    with pytest.raises(ValueError, match="Unknown theme"):
        service.set_active_theme("unknown")


def test_loads_complete_legacy_colors_palette(tmp_path):
    data = {"colors": {"primary": "#123456"}}
    path = tmp_path / "theme.json"
    write_theme_file(path, data)

    service = ThemeService(str(path))

    assert service.get_active_theme() == "dark"
    assert service.get_color("primary") == "#123456"
    assert service.get_color("background") == "#1e1e1e"


def test_stylesheet_does_not_add_borders_to_every_frame():
    stylesheet = ThemeService(str(THEME_FILE)).get_stylesheet()

    assert "QFrame {" not in stylesheet
    assert "QListWidget::item:selected" in stylesheet
    assert "border-radius: 6px;" in stylesheet
    assert "QScrollBar:vertical" in stylesheet
    assert "QScrollBar:horizontal" in stylesheet
    assert "QScrollBar::handle:vertical" in stylesheet
    assert "QScrollBar::handle:horizontal" in stylesheet


def test_stable_card_colors_are_deterministic():
    assert get_stable_card_color("device-1") == get_stable_card_color("device-1")
    assert get_stable_card_color("device-1") in {
        "sky",
        "tangerine",
        "pink",
        "leaf",
        "turquoise",
    }


def test_harlequin_stylesheet_contains_card_palette():
    service = ThemeService(str(THEME_FILE))
    service.set_active_theme("harlequin")
    stylesheet = service.get_stylesheet()

    assert "background-color: #83C9FF" in stylesheet
    assert "background-color: #FFAD75" in stylesheet
    assert "background-color: #FF91B5" in stylesheet
    assert "background-color: #9DDB69" in stylesheet
    assert "background-color: #63D3C1" in stylesheet


def test_stylesheet_uses_configurable_status_and_danger_colors(tmp_path):
    data = read_default_theme()
    data["active_theme"] = "dark"
    data["themes"]["dark"].update(
        {
            "device_connected_background": "#123456",
            "device_disconnected_border": "#234567",
            "activity_success_border": "#345678",
            "activity_failed_background": "#456789",
            "danger_background": "#56789a",
            "danger_hover_background": "#6789ab",
            "danger_text": "#789abc",
        }
    )
    path = tmp_path / "theme.json"
    write_theme_file(path, data)
    stylesheet = ThemeService(str(path)).get_stylesheet()

    assert "background-color: #123456" in stylesheet
    assert "border-color: #234567" in stylesheet
    assert "border-left: 3px solid #345678" in stylesheet
    assert "background-color: #456789" in stylesheet
    assert "background-color: #56789a" in stylesheet
    assert "color: #789abc" in stylesheet

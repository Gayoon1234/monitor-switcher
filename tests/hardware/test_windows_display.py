import pytest

import app.hardware.windows_display as windows_display_module
from app.models.display import Display, InputType
from monitorcontrol import InputSource
from monitorcontrol.vcp.vcp_abc import VCPError


class FakeVcp:
    def __init__(self, description="Test Monitor"):
        self.description = description


class FakeDisplayObject:
    def __init__(
        self,
        *,
        capabilities=None,
        current_input=None,
        capabilities_error=None,
        current_input_error=None,
        brightness=None,
        brightness_error=None,
        description="Test Monitor",
    ):
        self.capabilities = capabilities
        self.current_input = current_input
        self.capabilities_error = capabilities_error
        self.current_input_error = current_input_error
        self.brightness = brightness
        self.brightness_error = brightness_error
        self.vcp = FakeVcp(description)
        self.set_input_calls = []
        self.set_luminance_calls = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def get_vcp_capabilities(self):
        if self.capabilities_error is not None:
            raise self.capabilities_error
        return self.capabilities or {}

    def get_input_source(self):
        if self.current_input_error is not None:
            raise self.current_input_error
        return self.current_input

    def set_input_source(self, input_id):
        self.set_input_calls.append(input_id)

    def get_luminance(self):
        if self.brightness_error is not None:
            raise self.brightness_error
        return self.brightness

    def set_luminance(self, brightness):
        self.set_luminance_calls.append(brightness)


class FakeWmiDevice:
    def __init__(self, device_id, name=None):
        self.DeviceID = device_id
        self.Name = name


class FakeWmi:
    def __init__(self, devices):
        self.devices = devices

    def InstancesOf(self, class_name):
        assert class_name == "Win32_PnPEntity"
        return self.devices


def make_display(display_id="display-001"):
    return Display(
        id=display_id,
        name="Test Display",
        windows_device_id="DISPLAY\\TEST",
        inputs=[],
        current_input=None,
    )


def test_switch_input_updates_mapped_display(monkeypatch):
    display_object = FakeDisplayObject()
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [display_object],
    )
    controller = windows_display_module.WindowsDisplayController()
    display = make_display()
    controller.set_displays([display])

    controller.switch_input("display-001", "HDMI1")

    assert display_object.set_input_calls == ["HDMI1"]
    assert display.current_input == "HDMI1"


def test_switch_input_rejects_unknown_display(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()

    with pytest.raises(KeyError, match="Display not configured"):
        controller.switch_input("display-999", "HDMI1")


def test_set_brightness_updates_mapped_display(monkeypatch):
    display_object = FakeDisplayObject(brightness=40)
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [display_object],
    )
    controller = windows_display_module.WindowsDisplayController()
    display = make_display()
    controller.set_displays([display])

    controller.set_brightness("display-001", 65)

    assert display_object.set_luminance_calls == [65]
    assert display.brightness == 65


def test_set_brightness_rejects_unknown_display(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()

    with pytest.raises(KeyError, match="Display not configured"):
        controller.set_brightness("display-999", 65)


def test_get_displays_enumerates_pnp_devices(monkeypatch):
    display_object = FakeDisplayObject(
        brightness=58,
        capabilities={
            "inputs": [
                type("InputSource", (), {"name": "HDMI1"})(),
                type("InputSource", (), {"name": "DVI1"})(),
                type("InputSource", (), {"name": "ANALOG1"})(),
                type("InputSource", (), {"name": "UNKNOWN"})(),
                type("InputSource", (), {})(),
            ]
        },
        current_input=next(
            source.value
            for source in InputSource
            if source.name == "HDMI1"
        ),
    )
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [display_object],
    )
    wmi = FakeWmi(
        [
            FakeWmiDevice("USB\\NOT_A_DISPLAY", "USB Device"),
            FakeWmiDevice("DISPLAY\\TEST", "Test Display"),
        ]
    )
    monkeypatch.setattr(
        windows_display_module.win32com,
        "client",
        type(
            "FakeClient",
            (),
            {"GetObject": staticmethod(lambda _path: wmi)},
        ),
    )

    controller = windows_display_module.WindowsDisplayController()
    displays = controller.get_displays()

    assert len(displays) == 1
    assert displays[0].id == "display-001"
    assert displays[0].name == "Test Display"
    assert [(item.input_id, item.input_type) for item in displays[0].inputs] == [
        ("HDMI1", InputType.HDMI),
        ("DVI1", InputType.DVI),
        ("ANALOG1", InputType.ANALOG),
    ]
    assert displays[0].current_input == "HDMI1"
    assert displays[0].brightness == 58


def test_get_brightness_handles_unavailable_monitor(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()

    assert controller._get_brightness(
        FakeDisplayObject(brightness_error=RuntimeError("unsupported"))
    ) is None
    assert controller._get_brightness(None) is None


def test_read_vcp_retries_transient_vcp_error(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    delays = []
    monkeypatch.setattr(
        windows_display_module.time,
        "sleep",
        delays.append,
    )
    controller = windows_display_module.WindowsDisplayController()
    display_object = FakeDisplayObject()
    calls = []

    def read():
        calls.append(None)
        if len(calls) == 1:
            raise VCPError("temporary communication failure")
        return 42

    assert controller._read_vcp(display_object, read) == 42
    assert len(calls) == 2
    assert delays == [
        windows_display_module._VCP_RETRY_DELAY_SECONDS,
        windows_display_module._VCP_COMMAND_DELAY_SECONDS,
    ]


def test_read_vcp_reraises_after_retry_limit(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    monkeypatch.setattr(windows_display_module.time, "sleep", lambda _delay: None)
    controller = windows_display_module.WindowsDisplayController()
    display_object = FakeDisplayObject()
    calls = []

    def read():
        calls.append(None)
        raise VCPError("monitor communication failed")

    with pytest.raises(VCPError, match="monitor communication failed"):
        controller._read_vcp(display_object, read)

    assert len(calls) == windows_display_module._VCP_READ_ATTEMPTS


@pytest.mark.parametrize(
    ("description", "current_input_error", "expected"),
    [
        ("Other Monitor", RuntimeError("unsupported"), []),
        (
            "HP w1907 Wide LCD Monitor",
            None,
            [
                ("ANALOG1", InputType.ANALOG),
                ("DVI1", InputType.DVI),
            ],
        ),
    ],
)
def test_get_inputs_handles_unavailable_capabilities(
    monkeypatch,
    caplog,
    description,
    current_input_error,
    expected,
):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()
    display_object = FakeDisplayObject(
        capabilities_error=RuntimeError("unsupported"),
        current_input_error=current_input_error,
        description=description,
    )

    inputs = controller._get_inputs(display_object)

    assert [
        (item.input_id, item.input_type)
        for item in inputs
    ] == expected

    if description == "HP w1907 Wide LCD Monitor":
        assert "using the known input list" in caplog.text
        assert not any(record.levelname == "ERROR" for record in caplog.records)


def test_get_inputs_returns_empty_without_object(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()

    assert controller._get_inputs(None) == []
    assert controller._get_current_input(None, []) is None


def test_get_current_input_handles_errors(monkeypatch):
    monkeypatch.setattr(
        windows_display_module,
        "get_monitors",
        lambda: [],
    )
    controller = windows_display_module.WindowsDisplayController()

    assert controller._get_current_input(
        FakeDisplayObject(current_input_error=RuntimeError("unsupported")),
        [],
    ) is None

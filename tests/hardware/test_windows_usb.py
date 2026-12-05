import pytest

import app.hardware.windows_usb as windows_usb_module


class FakePythonCom:
    def __init__(self):
        self.initialized = 0
        self.uninitialized = 0

    def CoInitialize(self):
        self.initialized += 1

    def CoUninitialize(self):
        self.uninitialized += 1


class FakeDevice:
    def __init__(
        self,
        *,
        present=True,
        device_id=None,
        name=None,
    ):
        self.Present = present
        self.DeviceID = device_id
        self.Name = name


class FakeWmi:
    def __init__(self, devices):
        self.devices = devices
        self.requested_class = None

    def InstancesOf(self, class_name):
        self.requested_class = class_name
        return self.devices


def test_windows_usb_enumerates_only_present_usb_devices(monkeypatch):
    pythoncom = FakePythonCom()
    wmi = FakeWmi(
        [
            FakeDevice(present=False, device_id="USB\\HIDDEN"),
            FakeDevice(present=True, device_id=None),
            FakeDevice(present=True, device_id="DISPLAY\\TEST"),
            FakeDevice(
                present=True,
                device_id="USB\\NAMED",
                name="Named Device",
            ),
            FakeDevice(
                present=True,
                device_id="USB\\UNNAMED",
                name=None,
            ),
        ]
    )

    monkeypatch.setattr(windows_usb_module, "pythoncom", pythoncom)
    monkeypatch.setattr(
        windows_usb_module.win32com,
        "client",
        type(
            "FakeClient",
            (),
            {"GetObject": staticmethod(lambda _path: wmi)},
        ),
    )

    devices = windows_usb_module.WindowsUsbDeviceMonitor().get_devices()

    assert wmi.requested_class == "Win32_PnPEntity"
    assert pythoncom.initialized == 1
    assert pythoncom.uninitialized == 1
    assert [
        (device.windows_device_id, device.name)
        for device in devices
    ] == [
        ("USB\\NAMED", "Named Device"),
        ("USB\\UNNAMED", "USB\\UNNAMED"),
    ]


def test_windows_usb_always_uninitializes_com(monkeypatch):
    pythoncom = FakePythonCom()

    monkeypatch.setattr(windows_usb_module, "pythoncom", pythoncom)
    monkeypatch.setattr(
        windows_usb_module.win32com,
        "client",
        type(
            "FakeClient",
            (),
            {
                "GetObject": staticmethod(
                    lambda _path: (_ for _ in ()).throw(
                        RuntimeError("WMI unavailable")
                    )
                )
            },
        ),
    )

    with pytest.raises(RuntimeError, match="WMI unavailable"):
        windows_usb_module.WindowsUsbDeviceMonitor().get_devices()

    assert pythoncom.initialized == 1
    assert pythoncom.uninitialized == 1

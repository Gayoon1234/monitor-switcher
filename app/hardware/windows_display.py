import logging
import time
from collections.abc import Callable
from typing import TypeVar

import win32com.client

from monitorcontrol import InputSource, get_monitors
from monitorcontrol.vcp.vcp_abc import VCPError

from app.hardware.display import DisplayController, DisplayDiscovery
from app.models.display import Display, DisplayInput, InputType


logger = logging.getLogger(__name__)

_ReadResult = TypeVar("_ReadResult")
_VCP_READ_ATTEMPTS = 3
_VCP_COMMAND_DELAY_SECONDS = 0.05
_VCP_RETRY_DELAY_SECONDS = 0.1


class WindowsDisplayController(DisplayController, DisplayDiscovery):

    def __init__(self):
        self.display_objects = get_monitors()
        self.displays: list[Display] = []
        self._display_object_map: dict[str, object] = {}
        self._display_lookup: dict[str, Display] = {}

    def set_displays(self, displays: list[Display]) -> None:
        self.displays = displays
        self._display_lookup = {
            display.id: display
            for display in self.displays
        }
        self._display_object_map = {
            display.id: display_object
            for display, display_object in zip(self.displays, self.display_objects)
        }

    def switch_input(self, display_id: str, input_id: str) -> None:
        display_object = self._display_object_map.get(display_id)
        if display_object is None:
            raise KeyError(f"Display not configured for switching: {display_id}")

        with display_object:
            display_object.set_input_source(input_id)

        display = self._display_lookup.get(display_id)
        if display is not None:
            display.current_input = input_id

    def set_brightness(self, display_id: str, brightness: int) -> None:
        display_object = self._display_object_map.get(display_id)
        if display_object is None:
            raise KeyError(f"Display not configured for switching: {display_id}")

        with display_object:
            display_object.set_luminance(brightness)

        display = self._display_lookup.get(display_id)
        if display is not None:
            display.brightness = brightness

    def get_displays(self) -> list[Display]:
        wmi = win32com.client.GetObject("winmgmts:")
        # Win32_DesktopMonitor does not detect my beloved hp w1907, so PnPEntity it is.
        devices = wmi.InstancesOf("Win32_PnPEntity")

        display_devices = [
            device
            for device in devices
            if (device.DeviceID or "").startswith("DISPLAY\\")
        ]

        result = []

        for index, device in enumerate(display_devices):
            display_object = (
                self.display_objects[index]
                if index < len(self.display_objects)
                else None
            )

            inputs = self._get_inputs(display_object)
            current_input = self._get_current_input(display_object, inputs)
            brightness = self._get_brightness(display_object)

            result.append(
                Display(
                    id=f"display-{index + 1:03d}",
                    name=device.Name or device.DeviceID,
                    windows_device_id=device.DeviceID,
                    inputs=inputs,
                    current_input=current_input,
                    brightness=brightness,
                )
            )

        return result

    def _get_brightness(self, display_object) -> int | None:
        if display_object is None:
            return None

        try:
            return self._read_vcp(
                display_object,
                display_object.get_luminance,
            )
        except Exception:
            logger.exception(
                "Could not read brightness for display %r",
                display_object,
            )
            return None


    def _get_inputs(self, display_object) -> list[DisplayInput]:
        if display_object is None:
            return []

        try:
            capabilities = self._read_vcp(
                display_object,
                display_object.get_vcp_capabilities,
            )
        except Exception:
            vcp = getattr(display_object, "vcp", None)
            if (
                getattr(vcp, "description", None)
                == "HP w1907 Wide LCD Monitor"
            ):
                logger.warning(
                    "VCP capabilities are unavailable for %s; "
                    "using the known input list",
                    vcp.description,
                )
                return [
                    DisplayInput("ANALOG1", InputType.ANALOG),
                    DisplayInput("DVI1", InputType.DVI),
                ]

            logger.exception(
                "Could not read VCP capabilities for display %r",
                vcp,
            )
            return []

        return [
            display_input
            for input_source in capabilities.get("inputs", [])
            if (display_input := self._to_display_input(input_source)) is not None
        ]  

    def _to_display_input(self, input_source) -> DisplayInput | None:
        input_name = getattr(input_source, "name", None)

        if input_name is None:
            return None

        input_type = self._get_input_type(input_name)

        if input_type is None:
            return None

        return DisplayInput(
            input_id=input_name,
            input_type=input_type,
        )

    def _get_input_type(self, input_name: str) -> InputType | None:
        if input_name.startswith("HDMI"):
            return InputType.HDMI

        if input_name.startswith("DVI"):
            return InputType.DVI

        if input_name.startswith("ANALOG"):
            return InputType.ANALOG

        return None

    def _get_current_input(
        self,
        display_object,
        inputs: list[DisplayInput],
    ) -> str | None:
        if display_object is None:
            return None

        try:
            value = self._read_vcp(
                display_object,
                display_object.get_input_source,
            )
        except Exception:
            logger.exception(
                "Could not read the current input for display %r",
                display_object,
            )
            return None

        for input_source in InputSource:
            if input_source.value == value:
                return input_source.name

        return None

    def _read_vcp(
        self,
        display_object,
        read: Callable[[], _ReadResult],
    ) -> _ReadResult:
        for attempt in range(_VCP_READ_ATTEMPTS):
            try:
                with display_object:
                    value = read()
            except VCPError:
                if attempt + 1 == _VCP_READ_ATTEMPTS:
                    time.sleep(_VCP_COMMAND_DELAY_SECONDS)
                    raise
                time.sleep(_VCP_RETRY_DELAY_SECONDS)
            else:
                time.sleep(_VCP_COMMAND_DELAY_SECONDS)
                return value

        raise AssertionError("VCP read retry loop exited unexpectedly")
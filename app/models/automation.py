from dataclasses import dataclass
from enum import Enum

# Right now automations are only triggered by connecting or disconnecting
# usbs, however this can be expanded later
class TriggerType(Enum):
    DEVICE_CONNECTED = "device_connected"
    DEVICE_DISCONNECTED = "device_disconnected"

# Do nothing is useful as a placeholder.
class ActionType(Enum):
    SWITCH_INPUT = "switch_input"
    SET_BRIGHTNESS = "set_brightness"
    DO_NOTHING = "do_nothing"


@dataclass
class Trigger:
    type: TriggerType
    device_id: str


@dataclass
class Action:
    type: ActionType
    display_id: str | None = None
    input_id: str | None = None
    brightness: int | None = None

    def __post_init__(self):
        if self.type is ActionType.SET_BRIGHTNESS and self.brightness is None:
            self.brightness = 0


@dataclass
class Automation:
    id: str # internal use only
    name: str # "nice" name for UI
    enabled: bool # skip this automation if false
    trigger: Trigger # Trigger type + device id (i.e. when device X connects or disconnects) 
    actions: list[Action] # ActionType + display + input (i.e. switch display Y to input Z)

    def __post_init__(self):
        self.actions = sorted(
            self.actions,
            key=lambda action: action.type is not ActionType.SET_BRIGHTNESS,
        )
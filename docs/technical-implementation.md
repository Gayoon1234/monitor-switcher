---
id: technical-implementation
title: Technical implementation
sidebar_position: 1
---

This document describes the architecture of Monitor Switcher, including the main data models, hardware integration, persistence layer, event flow, and UI structure.

For fresh-clone setup instructions, see [How to start](./technical-implementation/how-to-start.md).

## Architecture diagrams

### Component architecture

```mermaid
flowchart TB
    subgraph Desktop["PySide6 Desktop Application"]
        Main["main.py<br/>Composition root"]
        Window["MainWindow"]
        Pages["UI Pages<br/>My Devices, Find Device, Automations, Activity, Settings"]
        ServiceEvents["QtServiceEventAdapter"]
        UsbPoller["QtUsbMonitorAdapter"]
    end

    subgraph Application["Application Services"]
        DisplayService["DisplayService"]
        UsbService["UsbService"]
        AutomationService["AutomationService"]
        UsbMonitorService["UsbMonitorService"]
        ThemeService["ThemeService"]
    end

    subgraph Domain["Domain Models"]
        ConfigModels["AppConfig / AppSettings / ConfigKey"]
        Models["Display / UsbDevice / Automation / Actions / Events"]
    end

    subgraph Persistence["Persistence"]
        ConfigRepo["ConfigRepository<br/>shared app-scoped instance"]
        ActivityRepo["ActivityRepository"]
        Config["config.json"]
        Theme["theme.json"]
        ActivityDB[("activity.db")]
    end

    subgraph Hardware["Windows Hardware"]
        DisplayController["WindowsDisplayController"]
        UsbMonitor["WindowsUsbDeviceMonitor"]
        WMI["Windows WMI"]
        MonitorControl["monitorcontrol"]
    end

    Main --> Window
    Main --> DisplayService
    Main --> UsbService
    Main --> AutomationService
    Main --> UsbMonitorService
    Main --> UsbPoller
    Main --> ThemeService

    Window --> Pages
    Window --> ServiceEvents
    Window --> AutomationService
    Pages --> DisplayService
    Pages --> UsbService
    Pages -->|"automation CRUD"| ConfigRepo

    ServiceEvents -->|"Qt signals"| Pages
    AutomationService -.->|"activity_events"| ServiceEvents
    UsbService -.->|"devices_changed"| ServiceEvents

    AutomationService --> DisplayService
    AutomationService --> ActivityRepo
    AutomationService --> Models
    UsbMonitorService --> Models
    DisplayService --> ConfigRepo
    DisplayService --> DisplayController
    UsbService --> UsbMonitor
    UsbService --> ConfigRepo
    UsbPoller --> UsbMonitorService
    UsbPoller --> UsbMonitor

    ConfigRepo --> ConfigModels
    ConfigRepo --> Config
    ConfigRepo -.->|"config_changed(ConfigKey)"| DisplayService
    ConfigRepo -.->|"config_changed(ConfigKey)"| UsbService
    ConfigRepo -.->|"config_changed(ConfigKey)"| AutomationService
    ConfigRepo -.->|"config_changed"| Pages
    ThemeService --> Theme
    ActivityRepo --> ActivityDB

    DisplayController --> MonitorControl
    DisplayController --> WMI
    UsbMonitor --> WMI
```

### Startup and dependency wiring

```mermaid
flowchart TD
    Entry["main.py"] --> QApplication["QApplication"]
    Entry --> Config["ConfigRepository<br/>shared app-scoped instance"]
    Entry --> Theme["ThemeService"]
    Entry --> DisplayHardware["WindowsDisplayController"]
    Entry --> UsbHardware["WindowsUsbDeviceMonitor"]

    Config -->|"load / validate"| AppConfig["AppConfig + AppSettings"]
    AppConfig -->|"serialize"| ConfigFile["config.json"]
    Config --> Display["DisplayService"]
    DisplayHardware --> Display

    Config --> Usb["UsbService"]
    UsbHardware --> Usb

    Entry --> Activity["ActivityRepository"]
    Config --> Automation["AutomationService"]
    Config -.->|"config_changed(ConfigKey)"| Display
    Config -.->|"config_changed(ConfigKey)"| Usb
    Config -.->|"config_changed(ConfigKey)"| Automation
    Display --> Automation
    Activity --> Automation
    Config -->|"USB monitoring settings"| Entry

    Entry --> MonitorService["UsbMonitorService"]
    MonitorService -->|"device_events subscription"| Automation
    Entry --> QtUsb["QtUsbMonitorAdapter"]
    UsbHardware --> QtUsb
    QtUsb --> MonitorService

    Entry --> Window["MainWindow"]
    Config --> Window
    Display --> Window
    Usb --> Window
    Automation --> Window
    Theme --> Window
    QtUsb --> Window
    Window --> Pages["MainWindow pages"]
    Window --> ServiceEvents["QtServiceEventAdapter"]
    Automation -->|"activity_events"| ServiceEvents
    Usb -->|"devices_changed"| ServiceEvents
    Config -.->|"config_changed"| Pages
    ServiceEvents -->|"Qt signals"| Pages
    Window -->|"app.exec()"| Running["Qt Event Loop"]
```

### USB event and automation sequence

```mermaid
sequenceDiagram
    participant Timer as QtUsbMonitorAdapter
    participant Poll as QRunnable
    participant USB as WindowsUsbDeviceMonitor
    participant Monitor as UsbMonitorService
    participant Automation as AutomationService
    participant Display as DisplayService
    participant Hardware as WindowsDisplayController
    participant QtEvents as QtServiceEventAdapter
    participant ActivityPage
    participant Log as ActivityRepository

    loop Every configured interval
        Timer->>Poll: Start USB polling task
        Poll->>USB: get_devices()
        USB-->>Poll: Live UsbDevice list
        Poll-->>Timer: completed(current device state)
        Timer->>Monitor: handle_state(current device state)
        alt State changed
            Monitor-->>Automation: device_events(DeviceEvent)
            Automation->>Automation: Match enabled automation
            Automation->>Log: Record automation triggered
            Automation-->>QtEvents: activity_events(ActivityEvent)
            QtEvents-->>ActivityPage: Qt activity_event signal
            loop Each action in brightness-first order
                alt Set brightness
                    Automation->>Display: set_brightness(displayId, value)
                    Display->>Hardware: set_brightness(displayId, value)
                    Hardware->>Hardware: monitorcontrol set_luminance(value)
                    Hardware-->>Display: Success or exception
                    Display-->>Automation: Return or raise
                else Switch input
                    Automation->>Display: switch_input(displayId, inputId)
                    Display->>Hardware: switch_input(displayId, inputId)
                    Hardware->>Hardware: monitorcontrol set_input_source(inputId)
                    Hardware-->>Display: Success or exception
                    Display-->>Automation: Return or raise
                else Do nothing
                    Automation->>Automation: Skip action
                end
                opt Hardware action attempted
                    Automation->>Log: Record action result
                    Automation-->>QtEvents: activity_events(ActivityEvent)
                    QtEvents-->>ActivityPage: Qt activity_event signal
                end
            end
        end
    end
```

### Domain model relationships

```mermaid
classDiagram
    class AppConfig {
        +list~Automation~ automations
        +list~Display~ displays
        +list~ConfiguredUsbDevice~ usb_devices
        +AppSettings settings
    }

    class AppSettings {
        +int activity_days
        +bool store_activity_logs
        +bool usb_monitor_enabled
        +int usb_monitor_interval_ms
        +str active_theme
    }

    class ConfigKey {
        <<enumeration>>
        AUTOMATIONS
        DISPLAYS
        USB_DEVICES
        SETTINGS
    }

    class Display {
        +str id
        +str name
        +str windows_device_id
        +list~DisplayInput~ inputs
        +str current_input
        +int brightness
    }

    class DisplayInput {
        +str input_id
        +InputType input_type
    }

    class UsbDevice {
        +str windows_device_id
        +str name
    }

    class ConfiguredUsbDevice {
        +str id
        +str windows_device_id
        +str nickname
    }

    class Automation {
        +str id
        +str name
        +bool enabled
        +Trigger trigger
        +list~Action~ actions
    }

    class Trigger {
        +TriggerType type
        +str device_id
    }

    class Action {
        +ActionType type
        +str display_id
        +str input_id
        +int brightness
    }

    class ActionType {
        <<enumeration>>
        SWITCH_INPUT
        SET_BRIGHTNESS
        DO_NOTHING
    }

    class DeviceEvent {
        +str device_id
        +DeviceEventType event_type
    }

    class ActivityEvent {
        +datetime timestamp
        +str event_type
        +str message
        +bool success
    }

    AppConfig "1" *-- "many" Automation : automations
    AppConfig "1" *-- "many" Display : displays
    AppConfig "1" *-- "many" ConfiguredUsbDevice : usb_devices
    AppConfig "1" *-- "1" AppSettings : settings
    ConfigKey ..> AppConfig : selects a section
    Display "1" *-- "many" DisplayInput
    Automation "1" *-- "1" Trigger
    Automation "1" *-- "many" Action
    Trigger --> ConfiguredUsbDevice : references device_id
    Action --> Display : references display_id
    DeviceEvent --> ConfiguredUsbDevice : references device_id
```

## 1. System overview

Monitor Switcher is a Windows desktop application with a layered architecture:

- hardware layer: Windows USB and display discovery / control
- domain model layer: lightweight dataclasses describing displays, USB devices, automations, and events
- service layer: repository access and business logic
- UI layer: PySide6 pages and widgets

The app runs as a single desktop process and uses an event-driven loop to monitor USB state changes. When a configured device connects or disconnects, the app checks matching automations and executes their brightness and input actions, applying brightness before switching inputs.

## 2. Runtime flow

The startup sequence in `main.py` is roughly:

1. Create the Qt application.
2. Build the theme service and apply the stylesheet.
3. Instantiate Windows-specific hardware controllers.
4. Load configuration from `config.json` and create the display service.
5. Create the automation service and activity repository.
6. Create the Qt USB monitor adapter and start polling when enabled.
7. Open the main window.

The runtime flow is:

```text
QtUsbMonitorAdapter (Qt timer + worker pool)
   -> UsbMonitorService.handle_state()
   -> publishes DeviceEvent through EventHook
   -> AutomationService.handle_device_event()
   -> matches trigger
   -> DisplayService.set_brightness() (if configured)
   -> WindowsDisplayController.set_brightness()
   -> monitorcontrol luminance change
   -> DisplayService.switch_input() (after brightness)
   -> WindowsDisplayController.switch_input()
   -> monitorcontrol input source change
```

## 3. Data models

The domain layer is intentionally small and centered on dataclasses.

### 3.1 Display hierarchy

Defined in `app/models/display.py`.

- `InputType` is an enum for supported display input families:
  - HDMI
  - ANALOG
  - DVI
  - DP
  - COMPOSITE

- `DisplayInput`
  - `input_id`: the input identifier used by monitorcontrol / Windows
  - `input_type`: the normalized category for the input

- `Display`
  - `id`: internal ID used in config and automation rules
  - `name`: display label shown in the UI
  - `windows_device_id`: Windows PnP device ID
  - `inputs`: list of supported inputs
  - `current_input`: last known active input
  - `brightness`: current DDC/CI luminance value, when supported

The display identity and inputs are persisted to `config.json` and used to map display IDs to actual hardware devices. Brightness is read from the monitor at startup and controlled from the My Devices page; the live value is not persisted. Windows VCP reads are spaced to accommodate slower monitor controllers and transient `VCPError` failures are retried twice.

### 3.2 USB device models

Defined in `app/models/usb_device.py`.

- `UsbDevice`
  - represents a discovered device that is connected right now
  - fields: `windows_device_id`, `name`

- `ConfiguredUsbDevice`
  - represents a user-saved USB device configuration
  - fields: `id`, `windows_device_id`, `nickname`

The UI keeps a distinction between a live connected device and a configured device entry so the same physical hardware can appear in multiple states.

### 3.3 Automation model

Defined in `app/models/automation.py`.

- `TriggerType`
  - `DEVICE_CONNECTED`
  - `DEVICE_DISCONNECTED`

- `ActionType`
  - `SWITCH_INPUT`
  - `SET_BRIGHTNESS`
  - `DO_NOTHING`

- `Trigger`
  - `type`: trigger event type
  - `device_id`: which configured USB device should trigger it

- `Action`
  - `type`: action kind
  - `display_id`: target display
  - `input_id`: target input source on that display
  - `brightness`: target brightness from 0 to 100 for `SET_BRIGHTNESS`

- `Automation`
  - `id`, `name`, `enabled`, `trigger`, `actions`

Automations can contain multiple actions, including switching an input and setting monitor brightness. Brightness actions are ordered before input-switch actions so the monitor is adjusted before changing inputs.

### 3.4 Event models

Defined in `app/models/device_event.py` and `app/models/activity_event.py`.

- `DeviceEvent`
  - carries `device_id` and `event_type` (`connected` or `disconnected`)

- `ActivityEvent`
  - stores timestamp, event type, message, and success flag

The activity log is written to SQLite so the UI can present a time-bounded event history without losing detail.

## 4. Persistence and storage

### 4.1 JSON configuration

`ConfigRepository` in `app/services/config_repository.py` saves and loads the app's state from `config.json`.

`main.py` creates one app-scoped repository and injects it into services and UI components. `AppConfig` and `AppSettings` in `app/models/config.py` model the persisted data, while `ConfigKey` selects a typed collection or the complete settings object.

The repository provides typed `get_config`, `update_config`, `add_config`, and `remove_config` operations. Collection operations validate their model types and use stable IDs for removal. Updates are persisted before a `config_changed` event is emitted, allowing services and UI components to refresh without keeping stale startup snapshots.

The JSON document contains these collections:

- `usb_devices`
- `automations`
- `displays`

It also stores application settings under `settings`. The `AppConfig` model validates JSON values and converts between the typed models and the persisted document.

### 4.2 SQLite activity log

`ActivityRepository` in `app/services/activity_repository.py` uses SQLite to store the event log in `activity.db`.

Schema:

```sql
CREATE TABLE IF NOT EXISTS activity_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    event_type TEXT NOT NULL,
    message TEXT NOT NULL,
    success INTEGER NOT NULL
)
```

It supports:

- append event rows
- load recent events in a time range
- clear all activity history

The activity page uses a `days` filter (`7`, `30`, `90`, `365`, or all) to decide which entries to show while preserving older rows in the database.

## 5. Hardware layer

### 5.1 USB monitor abstraction

Defined in `app/hardware/usb.py`.

- `UsbDeviceMonitor` is an abstract interface with a single method: `get_devices()`

The concrete implementation is `WindowsUsbDeviceMonitor` in `app/hardware/windows_usb.py`.

It enumerates all present Windows PnP devices, filters those whose `DeviceID` starts with `USB\\`, and converts them into `UsbDevice` objects.

### 5.2 Display hardware abstraction

Defined in `app/hardware/display.py`.

- `DisplayController` defines `switch_input(display_id, input_id)` and
  `set_brightness(display_id, brightness)`
- `DisplayDiscovery` defines `get_displays()`

The concrete implementation is `WindowsDisplayController` in `app/hardware/windows_display.py`.

That class combines:

- `win32com.client` to enumerate `Win32_PnPEntity` devices and locate matching displays
- `monitorcontrol` to query/change input sources and read/set brightness through DDC/CI
- a map of display IDs to live `monitorcontrol` display objects

The controller supports reading available inputs and current state, switching inputs, and setting brightness where the monitor supports DDC/CI. VCP reads are spaced and retried for transient failures.

## 6. Services layer

### 6.1 DisplayService

`DisplayService` in `app/services/display_service.py` is responsible for:

- loading persisted displays from config
- discovering active displays if no config exists
- refreshing current input and brightness state
- switching a display to a requested input
- setting display brightness

This service keeps the UI and automation logic decoupled from the raw display APIs.

### 6.2 UsbService

`UsbService` in `app/services/usb_service.py` handles configured USB devices
and publishes `devices_changed` through a framework-neutral event hook when
the saved device set changes. The Qt service-event adapter translates this
notification for UI pages.

It exposes:

- `get_devices()`: current live USB devices
- `get_configured_devices()`: saved USB devices from config
- `add_device()`, `update_device()`, `remove_device()`

### 6.3 UsbMonitorService

`UsbMonitorService` in `app/services/usb_monitor_service.py` compares USB
snapshots to the previous state without depending on Qt. The
`QtUsbMonitorAdapter` in `app/adapters/qt/usb_monitor_adapter.py` owns the Qt
timer and worker-pool enumeration (default 500 ms). Its enabled state and
interval can be changed from Settings and are persisted in the `settings`
object in `config.json`.

When the state changes, it publishes a `DeviceEvent` through `EventHook` with
either:

- `connected`
- `disconnected`

This is the core trigger path for automations.

### 6.4 AutomationService

`AutomationService` in `app/services/automation_service.py` is the central,
framework-independent automation engine.

It receives device events, checks whether any automation matches the event, and if so executes the configured actions.

The logic is:

- ignore disabled automations
- match by `device_id`
- match by connected/disconnected event type
- apply brightness actions before input-switch actions
- call `DisplayService.set_brightness()` and/or `DisplayService.switch_input()`
- log automation-trigger and action outcomes; raw device events are not stored

The service also exposes `get_activity_history()` and
`clear_activity_history()` for the Activity page, and publishes activity
updates through an `EventHook`.

### 6.5 ThemeService

`ThemeService` in `app/services/theme_service.py` loads and validates application palettes from `theme.json` and builds a stylesheet for the PySide6 UI. The JSON file defines the available palettes:

- dark
- hacker
- harlequin

The service contains only the dark fallback palette, used when `theme.json`
is missing or a palette omits a color. Additional palettes can be added under
`themes` in the JSON file.

Each palette can customize the danger-button colors (`danger_background`,
`danger_hover_background`, and `danger_text`), USB connection badge colors
(`device_connected_*` and `device_disconnected_*`), and activity result colors
(`activity_success_*` and `activity_failed_*`). The existing
`configured_*` and `unconfigured_*` colors control USB device cards.

The selected theme is saved in `config.json` under `settings.active_theme`;
`theme.json` contains palette definitions only.

## 7. UI layer

The app uses PySide6 widgets organized around a main window and multiple pages.

### 7.1 MainWindow

`app/ui/main_window.py` creates the sidebar and stacked pages:

- My Devices
- Find My Device
- Automations
- Activity
- Settings

It uses `QtServiceEventAdapter` to translate framework-neutral service events
into Qt signals for the Activity, My Devices, and Find My Device pages.

### 7.2 Pages

- `MyDevicesPage`: displays monitors with input and brightness controls, plus saved USB devices
- `FindMyDevicePage`: lets the user detect and add a USB device
- `AutomationsPage`: add/edit/delete automations
- `ActivityPage`: shows filtered event history
- `SettingsPage`: theme and activity history controls

The UI is designed to keep the core device and automation state in services while the page widgets remain thin wrappers around that state.

## 8. Libraries and dependencies

The project uses the following packages:

- `PySide6` for the desktop UI
- `monitorcontrol` for display input control and DDC/CI brightness
- `pywin32` for Windows COM / WMI access
- `sqlite3` (standard library) for activity persistence
- `json` and `pathlib` (standard library) for config persistence

## 9. Current design constraints and extension points

The project is intentionally narrow and practical, but a few design constraints matter:

- it is Windows-specific and not cross-platform
- the automation system currently watches only a single USB monitor loop in `main.py`
- automation triggers are limited to device connect/disconnect
- automation action types include input switching and brightness control
- display discovery depends on display enumeration behavior on each machine

The architecture is structured to be expanded:

- additional trigger types can be added to `TriggerType`
- additional action types can be added to `ActionType`
- new hardware adapters can be introduced behind the display/USB abstractions
- more complex automation logic can be introduced in the service layer without changing the UI drastically

## 10. Summary

Monitor Switcher is a small automation tool for Windows desktops that translates USB hardware events into display brightness and input changes. The architecture is intentionally simple: a hardware abstraction layer, a thin service layer, a dataclass-based domain model, and a PySide6 UI backed by config and SQLite persistence.

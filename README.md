# Monitor Switcher

**An open-source Windows software KVM companion that automatically switches monitor inputs based on USB device connection events.**

Monitor Switcher is a Windows desktop application built with Python and PySide6. It monitors USB device connections and disconnections, then executes configurable automation rules to switch monitor inputs between computers.

Designed for multi-computer workstations, Monitor Switcher complements existing USB KVM switches by automating the monitor input switching that would otherwise require manual intervention.

## Features

- **USB Device Detection** – Discover and monitor connected USB devices and peripherals.
- **Monitor Brightness Control** – Adjust brightness on displays that support DDC/CI.
- **Automatic Monitor Switching** – Switch display inputs in response to USB connection and disconnection events.
- **Configurable Automations** – Define rules that connect hardware events to input switching and brightness changes.
- **Multi-Monitor Management** – Coordinate input switching across multiple displays.
- **Device Discovery** – Identify connected hardware and associate devices with automation configurations.
- **Activity Logging** – Review device events and automation execution history.
- **Persistent Configuration** – Store device configurations, automations and application settings.

## How It Works

Monitor Switcher listens for USB device connection and disconnection events. When a configured device is detected, the application evaluates its automation rules and executes the corresponding monitor input switching actions.

For example, when switching a USB KVM from one computer to another, Monitor Switcher can detect the resulting USB device changes and automatically switch the connected monitors to the appropriate inputs.

This allows a shared multi-computer workstation to behave more like an integrated software-assisted KVM setup.

## Technology Stack

- **Language:** Python
- **Desktop UI:** PySide6 / Qt
- **Platform:** Windows
- **Persistence:** SQLite and application configuration
- **Hardware Integration:** USB device monitoring and monitor input control (DDC/CI where supported)

## Documentation

Explore the documentation for setup instructions, architecture details and implementation notes.

- [Documentation overview](docs/index.md)
- [Getting started](docs/technical-implementation/how-to-start.md)
- [Technical implementation](docs/technical-implementation.md)
- [Performance testing](docs/technical-implementation/performance-testing.md)
- [Roadmap](docs/road-map.md)

## Windows executable

To build the standalone Windows executable locally, run:

```powershell
.\build.ps1
```

The executable is written to `dist\MonitorSwitcher.exe`. To use a custom app
and executable icon, add your `.ico` file at
`assets\monitor-switcher.ico` before building.

Pushing a version tag such as `v1.0.0` builds the executable and attaches it to
the matching GitHub release. If no release exists for the tag, the workflow
creates one.

## Project Status

Monitor Switcher is an actively developed personal open-source project.

Hardware compatibility and supported monitor capabilities may vary depending on the connected devices and monitor support for input control.

See the [roadmap](docs/road-map.md) for planned improvements and development progress.

## Contributing

Suggestions, bug reports and contributions are welcome. If you encounter a hardware compatibility issue or have an idea for an improvement, feel free to open an issue or discussion.

---

**Monitor Switcher** – Automating the connection between your computers, peripherals and displays.

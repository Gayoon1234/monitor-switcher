---
id: how-to-start
title: How to start
sidebar_position: 2
---

Follow these steps to set up Monitor Switcher from a fresh clone on Windows.
The app uses Windows APIs and is not supported on macOS or Linux.

## Prerequisites

- Windows 10 or Windows 11
- Git
- Python 3.11 or newer
- uv
- A supported display connected to the computer

Install uv with Windows Package Manager:

```powershell
winget install --id=astral-sh.uv -e
```

Open a new PowerShell window and check that uv is available:

```powershell
uv --version
```

If Python is not installed, uv can install a managed Python version:

```powershell
uv python install 3.15
```

## Clone and set up

Clone the repository and move into its root directory:

```powershell
git clone https://github.com/Gayoon1234/monitor-switcher.git
cd monitor-switcher
```

Create the project environment and install its locked dependencies:

```powershell
uv sync
```

This creates `.venv` and installs the runtime and development dependencies
declared in `pyproject.toml` and `uv.lock`. Runtime dependencies include
PySide6, `monitorcontrol`, and (on Windows) `pywin32`. Development tools include
pytest, `pytest-cov`, and Ruff. You do not need to activate `.venv` when using
`uv run`.

## Start the app

From the repository root, run:

```powershell
uv run python main.py
```

## Create a Windows release

The GitHub Actions release workflow builds a standalone Windows executable
whenever a version tag matching `v*` is pushed. Before tagging a release, add
the app icon at `assets\monitor-switcher.ico`, then commit and push the icon and
all release changes to `main`.

From the repository root, tag the release commit and push the tag. Replace
`v1.0.0` with the version you are releasing:

```powershell
git switch main
git pull --ff-only
git tag v1.0.0
git push origin v1.0.0
```

The workflow builds `MonitorSwitcher.exe` and attaches it to the GitHub release
for that tag. It creates the release if one does not already exist. Check the
repository's **Actions** tab for the build result and **Releases** for the
executable. The icon must be included in the commit the tag points to; pushing
an icon to `main` after tagging does not change that release build.

## Run tests and code checks

```powershell
uv run pytest
uv run ruff check .
```

To run the tests and see code coverage for the `app` package, including
uncovered line numbers, run:

```powershell
uv run pytest --cov=app --cov-report=term-missing
```

To generate and open a detailed HTML coverage report:

```powershell
uv run pytest --cov=app --cov-report=html
Start-Process htmlcov\index.html
```

To format Python files after making changes:

```powershell
uv run ruff format .
```

## Configuration on a new computer

The repository includes `config.json`, which can contain device and display
identifiers from another computer. Review it before starting the app. If you
want a fresh configuration, back up and remove `config.json` from your clone;
the app will discover connected displays and create a new configuration.

## Updating dependencies

Edit dependency declarations in `pyproject.toml`, then update the lockfile and
environment:

```powershell
uv lock
uv sync
```

## Develop the documentation site

From the repository root, install the documentation dependencies and start the
local site:

```powershell
cd docs
npm install
npm start
```

Create a production build with:

```powershell
npm run build
```

The generated static site is written to `docs/build/`.

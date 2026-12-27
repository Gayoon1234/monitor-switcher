$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

uv sync --locked --group dev
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$pyinstallerArgs = @(
    "--noconfirm",
    "--clean",
    "--onefile",
    "--windowed",
    "--name", "MonitorSwitcher",
    "--add-data", "theme.json;.",
    "main.py"
)

$iconPath = "assets\monitor-switcher.ico"
if (Test-Path $iconPath -PathType Leaf) {
    $pyinstallerArgs += @(
        "--icon", $iconPath,
        "--add-data", "$iconPath;assets"
    )
} else {
    Write-Host "No app icon found at $iconPath; building without a custom icon."
}

uv run --locked --group dev pyinstaller @pyinstallerArgs
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

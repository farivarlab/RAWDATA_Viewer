param(
    [string]$DataFile = "",
    [ValidateSet("light", "dark", "cockpit", "modern-light")][string]$Theme
)
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$logDirectory = Join-Path $PSScriptRoot ".cache"
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$launcherLog = Join-Path $logDirectory "launcher.log"
try {
    $envPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
    if (-not (Test-Path -LiteralPath $envPython)) {
        $launcher = Get-Command py -ErrorAction SilentlyContinue
        if ($launcher) {
            & $launcher.Source -3 -m venv .venv *> $launcherLog
        } else {
            $launcher = Get-Command python -ErrorAction SilentlyContinue
            if (-not $launcher) { throw "Install Python 3.10 or newer, then run the launcher again." }
            & $launcher.Source -m venv .venv *> $launcherLog
        }
        if ($LASTEXITCODE -ne 0) { throw "Could not create the Python environment. Install Python 3.10 or newer." }
    }
    & $envPython -c "import importlib.util,sys; sys.exit(0 if all(importlib.util.find_spec(p) for p in ('PySide6','pyqtgraph','numpy','pandas','ismrmrd')) else 1)"
    if ($LASTEXITCODE -ne 0) {
        & $envPython -m pip --disable-pip-version-check install -r (Join-Path $PSScriptRoot "requirements.txt") *> $launcherLog
        if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed. Details: $launcherLog" }
    }
    $guiPython = Join-Path $PSScriptRoot ".venv\Scripts\pythonw.exe"
    if (-not (Test-Path -LiteralPath $guiPython)) { throw "The Python environment does not contain pythonw.exe. Recreate .venv with a Windows Python installation." }
    # The normal desktop entry starts the GUI interpreter directly, avoiding
    # both a console window and the bootstrap check on subsequent launches.
    $shortcutShell = New-Object -ComObject WScript.Shell
    # Shortcuts from earlier names become Erebix.lnk, keeping their icon location.
    $namedShortcut = Join-Path $PSScriptRoot "Erebix.lnk"
    foreach ($legacyName in @("Raw MRI Data Explorer.lnk", "Raw Data Explorer.lnk")) {
        $legacyShortcut = Join-Path $PSScriptRoot $legacyName
        if (-not (Test-Path -LiteralPath $legacyShortcut)) { continue }
        if (Test-Path -LiteralPath $namedShortcut) {
            Remove-Item -LiteralPath $legacyShortcut
        } else {
            Move-Item -LiteralPath $legacyShortcut -Destination $namedShortcut
        }
    }
    $shortcut = $shortcutShell.CreateShortcut($namedShortcut)
    $shortcut.TargetPath = $guiPython
    $shortcut.Arguments = "-m siemens_explorer"
    $shortcut.WorkingDirectory = $PSScriptRoot
    # The app switches this to a content-versioned ICO when the logo changes.
    # Preserve that path here so bootstrap launches do not restore a stale icon.
    if (-not $shortcut.IconLocation) {
        $shortcut.IconLocation = (Join-Path $PSScriptRoot "siemens_explorer\resources\app.ico") + ",0"
    }
    $shortcut.Description = "Open Erebix, the Siemens Twix raw data viewer, without a terminal"
    $shortcut.Save()
    $appArgs = @("-m", "siemens_explorer")
    if ($Theme) { $appArgs += @("--theme", $Theme) }
    if ($DataFile) { $appArgs += $DataFile }
    $quotedArgs = @($appArgs | ForEach-Object {
        if ($_ -match '"') { throw "A launch argument contains an invalid quote." }
        '"' + $_ + '"'
    }) -join ' '
    Start-Process -FilePath $guiPython -ArgumentList $quotedArgs -WorkingDirectory $PSScriptRoot -WindowStyle Normal -ErrorAction Stop | Out-Null
} catch {
    $_ | Out-String | Add-Content -LiteralPath $launcherLog
    Add-Type -AssemblyName System.Windows.Forms
    [System.Windows.Forms.MessageBox]::Show("The viewer could not start.`n`n$($_.Exception.Message)`n`nDetails: $launcherLog", "Erebix", 'OK', 'Error') | Out-Null
    exit 1
}

# AI Laptop Manager V2.6 — Battery Telemetry & WinGet Inventory

This branch extends the V2.5 Smart Control Center with two **opt-in read-only tools**.

## Battery provider
- Uses Windows PowerShell `Get-CimInstance Win32_Battery` to read *only* selected numeric properties.
- Displays capability flags to distinguish reported values from missing or unsupported measurements.
- Does not collect a battery serial number, Windows username or machine identity.
- Does **not** infer current amperes, watts, voltage, cycle count, or a battery-wear percentage.
- A valid-looking capacity number is not enough to infer health without validating unit semantics and hardware provider.
- Uses an explicit button; no background WMI polling or Windows elevation requests.

## Installed packages
- Runs the fixed command `winget list --disable-interactivity` only with user confirmation.
- The output is shown as native terminal text, **not** blindly parsed into uninstall identifiers.
- It does **not** accept package source agreements on the user's behalf.
- WinGet might contact its configured package sources; this is disclosed before the call.
- No install, uninstall, service modification, registry edit or forced RAM cleaning.

## Tests
- Synthetic battery snapshots exercise charge values, sentinel values, missing capabilities and privacy filtering.
- WinGet inventory tests prove there is no destructive action or implicit source-agreement acceptance.
- Windows CI runs all tests, constructs the full GUI and verifies the actual packaged EXE can self-initialize.

## Next steps
1. Verify on Dell G3 3500 and at least 2–4 other consenting laptops; record capability variance, not an accuracy percentage.
2. Add optional provider-specific voltage/wattage and cycle-count readers only where the hardware and driver reports reliable units.
3. Consider a separate, carefully sandboxed WinGet uninstall review workflow, with exact package IDs and optional elevation.
4. Fix the unrelated `main` Windows duplicate-file hard-link test failure separately, without bypassing safety tests.

## Microsoft documentation
- https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-battery
- https://learn.microsoft.com/en-us/windows/package-manager/winget/list
- https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options

Never initialize, format, run repair writes, or attempt data recovery on an unknown or failing USB device.

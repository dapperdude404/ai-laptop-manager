"""Read-only Windows battery-provider diagnostics with explicit capability reporting.

Windows Win32_Battery is not a universal power sensor: battery capacity, wear,
cycle counts, amperage and wattage may be unavailable. Never fabricate them.
The output is scoped to numeric status fields; excludes device serials/names.
"""
from __future__ import annotations

import json
import os
import subprocess

SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$records = @(Get-CimInstance -ClassName Win32_Battery -ErrorAction Stop |
    Select-Object EstimatedChargeRemaining,BatteryStatus,EstimatedRunTime,DesignCapacity,FullChargeCapacity)
@{ batteries=$records } | ConvertTo-Json -Depth 4 -Compress
"""

def _number(value, lower, upper):
    if isinstance(value, bool):
        return None
    try:
        number = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if lower <= number <= upper else None

def normalize_battery_provider(payload):
    """Normalize CIM provider output without extrapolating missing quantities."""
    if not isinstance(payload, dict):
        raise ValueError("Battery provider returned an unexpected response.")
    source = payload.get("batteries", [])
    if source is None:
        source = []
    if not isinstance(source, list):
        source = [source]
    clean = []
    for battery in source:
        if not isinstance(battery, dict):
            continue
        charge = _number(battery.get("EstimatedChargeRemaining"), 0, 100)
        status = _number(battery.get("BatteryStatus"), 0, 20)
        # Win32_Battery uses minutes, but drivers may return sentinel/unknown.
        runtime = _number(battery.get("EstimatedRunTime"), 1, 7*24*60)
        design = _number(battery.get("DesignCapacity"), 1, 10_000_000)
        full = _number(battery.get("FullChargeCapacity"), 1, 10_000_000)
        # Values may not be populated or use unknown units on some providers.
        clean.append({
            "charge_percent": charge,
            "status_code": status,
            "estimated_minutes": runtime,
            "design_capacity_raw": design,
            "full_charge_capacity_raw": full,
            "charge_cycle_count": None,
            "current_amperes": None,
            "power_watts": None,
            "voltage_volts": None,
        })
    return {
        "provider": "Windows Win32_Battery (CIM)",
        "batteries": clean,
        "capabilities": {
            "charge_percent": any(x["charge_percent"] is not None for x in clean),
            "estimated_runtime": any(x["estimated_minutes"] is not None for x in clean),
            "capacity_raw": any(x["design_capacity_raw"] is not None and x["full_charge_capacity_raw"] is not None for x in clean),
            "cycle_count": False,
            "amperes": False,
            "watts": False,
            "voltage": False,
        },
        "note": (
            "This Windows battery-provider snapshot cannot establish current draw, "
            "charge-cycle count, or battery health. Raw capacities may be missing or "
            "unsupported and are not used to derive a wear percentage. "
            "For detailed battery history, use an opt-in powercfg battery report."
        ),
    }

def battery_provider_snapshot(*, timeout=20):
    """Fixed read-only command; never accepts a user-provided shell expression."""
    if os.name != "nt":
        raise RuntimeError("Battery provider is available on Windows only.")
    if not isinstance(timeout, (int, float)) or not 1 <= timeout <= 60:
        raise ValueError("Unsupported timeout.")
    try:
        process = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SCRIPT],
            shell=False, capture_output=True, text=True, errors="replace",
            timeout=timeout, creationflags=0x08000000,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("Battery provider could not be queried.") from exc
    if process.returncode != 0:
        raise RuntimeError("Windows battery provider unavailable. No changes were made.")
    try:
        return normalize_battery_provider(json.loads(process.stdout))
    except (ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError("Windows battery provider returned unreadable data.") from exc

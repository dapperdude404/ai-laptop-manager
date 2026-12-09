"""Read-only, opt-in WinGet installed-app inventory.

Do not turn localized terminal columns into unverified package identities.
This module runs only a fixed 'winget list' command: never install/uninstall.
WinGet may consult its configured repositories when listing packages.
"""
from __future__ import annotations

import os
import re
import subprocess

# Intentionally do not silently accept third-party source licence agreements.
ARGS = ("winget", "list", "--disable-interactivity")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

def sanitize_output(text, *, limit=65000):
    text = ANSI.sub("", str(text))
    text = text.replace("\x00", "")
    # Remove terminal control characters, preserving ordinary lines and tabs.
    text = "".join(c for c in text if ord(c) >= 32 or c in "\r\n\t")
    return text[:limit]

def inspect_installed_packages(*, timeout=45):
    """Return native WinGet display text; never parse localized columns into IDs."""
    if os.name != "nt":
        raise RuntimeError("WinGet inventory requires Windows.")
    if not isinstance(timeout, (int, float)) or not 2 <= timeout <= 120:
        raise ValueError("Invalid WinGet timeout.")
    try:
        process = subprocess.run(
            list(ARGS), shell=False, capture_output=True,
            text=True, errors="replace", timeout=timeout,
            creationflags=0x08000000,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("WinGet is not installed or not in PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("WinGet inventory timed out. No uninstall was attempted.") from exc
    except OSError as exc:
        raise RuntimeError("Could not query WinGet inventory.") from exc
    return {
        "command": "winget list --disable-interactivity",
        "exit_code": process.returncode,
        "text": sanitize_output(process.stdout or process.stderr),
        "read_only": True,
        "note": (
            "Read-only inventory; not an install/uninstall action. WinGet may contact "
            "configured package sources and source agreements may be needed. "
            "Names/IDs in terminal text are not validated package identifiers. "
            "Use Windows Settings to uninstall after reviewing the exact application."
        ),
    }

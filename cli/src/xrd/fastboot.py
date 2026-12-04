"""Read-only fastboot access.

Only `fastboot devices` and `fastboot getvar all` are used. Standard fastboot
variables do not include the Android build number, so a build number is only
found if the bootloader happens to report one.
"""

import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

from .detector import looks_like_build

TIMEOUT = 30
INFO_PREFIX = "(bootloader) "


class FastbootError(Exception):
    """A user-facing fastboot problem."""


class Device(NamedTuple):
    serial: str
    mode: str


def find_fastboot(custom_path: Optional[str] = None) -> str:
    if custom_path:
        p = Path(custom_path).expanduser()
        if not p.is_file():
            raise FastbootError(f"Fastboot not found at the given path: {custom_path}")
        return str(p)
    found = shutil.which("fastboot")
    if not found:
        raise FastbootError(
            "Fastboot was not found in PATH. Install Android platform-tools "
            "or pass its location with --path."
        )
    return found


def _run(exe: str, args: List[str]) -> str:
    try:
        proc = subprocess.run(
            [exe] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # fastboot prints getvar output to stderr
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        raise FastbootError("Fastboot timed out.")
    except OSError as exc:
        raise FastbootError(f"Could not run fastboot: {exc}")
    out = proc.stdout.decode("utf-8", "replace")
    if proc.returncode != 0:
        raise FastbootError(f"Fastboot failed: {out.strip() or 'unknown error'}")
    return out


def parse_devices(output: str) -> List[Device]:
    devices = []
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            devices.append(Device(parts[0], parts[1]))
    return devices


def list_devices(exe: str) -> List[Device]:
    return parse_devices(_run(exe, ["devices"]))


def select_device(devices: List[Device], serial: Optional[str]) -> Device:
    if serial:
        for dev in devices:
            if dev.serial == serial:
                return dev
        raise FastbootError(f"Device with serial {serial} is not in fastboot mode.")
    if not devices:
        raise FastbootError(
            "No device in fastboot mode found. Reboot the device to the bootloader first."
        )
    if len(devices) > 1:
        listing = "\n".join(f"  {d.serial}\t{d.mode}" for d in devices)
        raise FastbootError(
            "Multiple devices in fastboot mode:\n"
            f"{listing}\n"
            "Choose one with: xrd usefastboot --serial SERIAL"
        )
    return devices[0]


def parse_getvar_all(output: str) -> Dict[str, str]:
    """Parse `fastboot getvar all` output into a {name: value} dict."""
    result: Dict[str, str] = {}
    for line in output.splitlines():
        line = line.strip()
        if line.startswith(INFO_PREFIX):
            line = line[len(INFO_PREFIX):]
        name, sep, value = line.partition(":")
        if sep and name and " " not in name.strip():
            result[name.strip()] = value.strip()
    return result


def getvar_all(exe: str, serial: str) -> Dict[str, str]:
    return parse_getvar_all(_run(exe, ["-s", serial, "getvar", "all"]))


def find_build_number(variables: Dict[str, str]) -> Optional[str]:
    """Return the first variable value that has the Xiaomi build number format."""
    for value in variables.values():
        if looks_like_build(value):
            return value
    return None


def devices_in_fastboot(adb_path: Optional[str] = None) -> List[Device]:
    """Best-effort, silent lookup used for hints. Never raises."""
    try:
        exe = None
        if adb_path:
            sibling = Path(adb_path).with_name(
                "fastboot.exe" if adb_path.lower().endswith(".exe") else "fastboot"
            )
            if sibling.is_file():
                exe = str(sibling)
        exe = exe or shutil.which("fastboot")
        return list_devices(exe) if exe else []
    except Exception:
        return []

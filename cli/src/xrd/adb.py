"""Read-only ADB access. Only `adb devices` and `adb shell getprop` are used."""

import shutil
import subprocess
from pathlib import Path
from typing import List, NamedTuple, Optional

TIMEOUT = 15


class AdbError(Exception):
    """A user-facing ADB problem."""


class Device(NamedTuple):
    serial: str
    state: str


def find_adb(custom_path: Optional[str] = None) -> str:
    if custom_path:
        p = Path(custom_path).expanduser()
        if not p.is_file():
            raise AdbError(f"ADB not found at the given path: {custom_path}")
        return str(p)
    found = shutil.which("adb")
    if not found:
        raise AdbError(
            "ADB was not found in PATH. Install Android platform-tools "
            "or pass its location with --path."
        )
    return found


def _run(adb: str, args: List[str]) -> str:
    try:
        proc = subprocess.run(
            [adb] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        raise AdbError("ADB timed out.")
    except OSError as exc:
        raise AdbError(f"Could not run ADB: {exc}")
    if proc.returncode != 0:
        msg = proc.stderr.decode("utf-8", "replace").strip() or "unknown error"
        raise AdbError(f"ADB failed: {msg}")
    return proc.stdout.decode("utf-8", "replace")


def parse_devices(output: str) -> List[Device]:
    devices = []
    for line in output.splitlines()[1:]:  # skip "List of devices attached"
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("*"):
            devices.append(Device(parts[0], parts[1]))
    return devices


def list_devices(adb: str) -> List[Device]:
    return parse_devices(_run(adb, ["devices"]))


def select_device(devices: List[Device], serial: Optional[str]) -> Device:
    if serial:
        for dev in devices:
            if dev.serial == serial:
                return dev
        raise AdbError(f"Device with serial {serial} is not connected.")
    if not devices:
        raise AdbError("No device connected. Enable USB debugging and connect a device.")
    if len(devices) > 1:
        listing = "\n".join(f"  {d.serial}\t{d.state}" for d in devices)
        raise AdbError(
            "Multiple devices connected:\n"
            f"{listing}\n"
            "Choose one with: xrd useadb --serial SERIAL"
        )
    return devices[0]


def check_state(dev: Device) -> None:
    if dev.state == "unauthorized":
        raise AdbError(
            f"Device {dev.serial} is unauthorized. Accept the USB debugging "
            "prompt on the device and try again."
        )
    if dev.state == "offline":
        raise AdbError(
            f"Device {dev.serial} is offline. Reconnect the cable or restart ADB."
        )
    if dev.state != "device":
        raise AdbError(f"Device {dev.serial} is in unsupported state: {dev.state}")


def getprop(adb: str, serial: str, name: str) -> str:
    return _run(adb, ["-s", serial, "shell", "getprop", name]).strip()


def get_build_number(adb: str, serial: str) -> str:
    for prop in ("ro.build.version.incremental", "ro.build.display.id"):
        value = getprop(adb, serial, prop)
        if value:
            return value
    raise AdbError("Could not read the build number from the device.")

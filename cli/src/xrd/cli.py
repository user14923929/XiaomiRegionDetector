import argparse
import sys
from typing import List, Optional

from . import __version__, adb, fastboot
from .detector import BuildFormatError, UnknownRegionError, detect

TITLE = "Xiaomi Region Detector"


def _print_result(build: str, code: str, region: str) -> None:
    print(TITLE)
    print()
    print(f"Build: {build}")
    print(f"Region Code: {code}")
    print(f"Region: {region}")


def _decode_and_print(build: str) -> int:
    try:
        result = detect(build)
    except (BuildFormatError, UnknownRegionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    _print_result(result.build, result.code, result.region)
    return 0


def _cmd_decode(args: argparse.Namespace) -> int:
    return _decode_and_print(args.build)


def _cmd_useadb(args: argparse.Namespace) -> int:
    try:
        exe = adb.find_adb(args.path)
        dev = adb.select_device(adb.list_devices(exe), args.serial)
        adb.check_state(dev)
        build = adb.get_build_number(exe, dev.serial)
    except adb.AdbError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if "No device connected" in str(exc) and fastboot.devices_in_fastboot(args.path):
            print(
                "Note: a device in fastboot mode was found. The build number cannot be "
                "read reliably from fastboot; boot the device into Android and try again, "
                "or try: xrd usefastboot",
                file=sys.stderr,
            )
        return 1
    return _decode_and_print(build)


def _cmd_usefastboot(args: argparse.Namespace) -> int:
    try:
        exe = fastboot.find_fastboot(args.path)
        dev = fastboot.select_device(fastboot.list_devices(exe), args.serial)
        variables = fastboot.getvar_all(exe, dev.serial)
    except fastboot.FastbootError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    build = fastboot.find_build_number(variables)
    if build is None:
        print(
            f"Error: the bootloader reported {len(variables)} variables, but none of them "
            "is a Xiaomi build number. Fastboot does not expose the Android build number "
            "on most devices. Boot into Android and use: xrd useadb",
            file=sys.stderr,
        )
        return 1
    return _decode_and_print(build)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="xrd",
        description="Xiaomi Region Detector - find the firmware region from a build number.",
    )
    parser.add_argument("--version", action="version", version=f"xrd {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    p_decode = sub.add_parser("decode", help="decode a build number")
    p_decode.add_argument("build", metavar="BUILD_NUMBER", help='e.g. "V14.0.5.0.TKLMIXM"')
    p_decode.set_defaults(func=_cmd_decode)

    p_adb = sub.add_parser("useadb", help="read the build number from a connected device via ADB")
    p_adb.add_argument("--path", help="path to the adb executable (default: search PATH)")
    p_adb.add_argument("--serial", "-s", help="device serial number (needed if several devices are connected)")
    p_adb.set_defaults(func=_cmd_useadb)

    p_fb = sub.add_parser(
        "usefastboot",
        help="look for a build number in the variables of a device in fastboot mode (best effort)",
    )
    p_fb.add_argument("--path", help="path to the fastboot executable (default: search PATH)")
    p_fb.add_argument("--serial", "-s", help="device serial number (needed if several devices are connected)")
    p_fb.set_defaults(func=_cmd_usefastboot)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

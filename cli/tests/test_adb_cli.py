import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from xrd import adb, cli


class AdbTests(unittest.TestCase):
    def test_parse_devices(self):
        out = "List of devices attached\nABC123\tdevice\nXYZ\tunauthorized\n\n"
        self.assertEqual(
            adb.parse_devices(out),
            [adb.Device("ABC123", "device"), adb.Device("XYZ", "unauthorized")],
        )

    def test_no_device(self):
        with self.assertRaises(adb.AdbError):
            adb.select_device([], None)

    def test_multiple_devices_lists_serials(self):
        devs = [adb.Device("A", "device"), adb.Device("B", "device")]
        with self.assertRaises(adb.AdbError) as ctx:
            adb.select_device(devs, None)
        self.assertIn("A", str(ctx.exception))
        self.assertIn("--serial", str(ctx.exception))

    def test_states(self):
        for state in ("unauthorized", "offline"):
            with self.assertRaises(adb.AdbError):
                adb.check_state(adb.Device("A", state))
        adb.check_state(adb.Device("A", "device"))

    def test_fallback_property(self):
        values = {"ro.build.version.incremental": "", "ro.build.display.id": "V14.0.5.0.TKLMIXM"}
        with mock.patch.object(adb, "getprop", side_effect=lambda a, s, n: values[n]):
            self.assertEqual(adb.get_build_number("adb", "A"), "V14.0.5.0.TKLMIXM")


class CliTests(unittest.TestCase):
    def test_decode_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["decode", "V14.0.5.0.TKLMIXM"])
        self.assertEqual(code, 0)
        self.assertEqual(
            buf.getvalue(),
            "Xiaomi Region Detector\n\nBuild: V14.0.5.0.TKLMIXM\nRegion Code: MI\nRegion: Global\n",
        )

    def test_decode_error(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(cli.main(["decode", "nonsense"]), 1)
        self.assertIn("Error:", err.getvalue())


if __name__ == "__main__":
    unittest.main()

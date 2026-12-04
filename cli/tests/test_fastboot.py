import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from xrd import cli, fastboot

SAMPLE = """(bootloader) version:0.4
(bootloader) version-bootloader:unknown
(bootloader) product:miatoll
(bootloader) serialno:abc123
(bootloader) secure:yes
Finished. Total time: 0.012s
"""


class FastbootTests(unittest.TestCase):
    def test_parse_devices(self):
        self.assertEqual(
            fastboot.parse_devices("ABC123\tfastboot\nXYZ\tfastboot\n"),
            [fastboot.Device("ABC123", "fastboot"), fastboot.Device("XYZ", "fastboot")],
        )

    def test_no_device(self):
        with self.assertRaises(fastboot.FastbootError):
            fastboot.select_device([], None)

    def test_multiple_devices(self):
        devs = [fastboot.Device("A", "fastboot"), fastboot.Device("B", "fastboot")]
        with self.assertRaises(fastboot.FastbootError) as ctx:
            fastboot.select_device(devs, None)
        self.assertIn("--serial", str(ctx.exception))

    def test_parse_getvar_all(self):
        v = fastboot.parse_getvar_all(SAMPLE)
        self.assertEqual(v["product"], "miatoll")
        self.assertNotIn("Finished.", v)

    def test_no_build_in_standard_vars(self):
        self.assertIsNone(fastboot.find_build_number(fastboot.parse_getvar_all(SAMPLE)))

    def test_build_found(self):
        v = fastboot.parse_getvar_all(SAMPLE + "(bootloader) custom-build:V14.0.5.0.TKLMIXM\n")
        self.assertEqual(fastboot.find_build_number(v), "V14.0.5.0.TKLMIXM")


class FastbootCliTests(unittest.TestCase):
    def _run(self, variables):
        patches = [
            mock.patch.object(fastboot, "find_fastboot", return_value="fastboot"),
            mock.patch.object(fastboot, "list_devices", return_value=[fastboot.Device("A", "fastboot")]),
            mock.patch.object(fastboot, "getvar_all", return_value=variables),
        ]
        out, err = io.StringIO(), io.StringIO()
        for p in patches:
            p.start()
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = cli.main(["usefastboot"])
        finally:
            mock.patch.stopall()
        return code, out.getvalue(), err.getvalue()

    def test_success(self):
        code, out, _ = self._run({"x": "V14.0.5.0.TKLEUXM"})
        self.assertEqual(code, 0)
        self.assertIn("Region: EEA (Europe)", out)

    def test_not_exposed(self):
        code, _, err = self._run({"product": "miatoll"})
        self.assertEqual(code, 1)
        self.assertIn("xrd useadb", err)


if __name__ == "__main__":
    unittest.main()

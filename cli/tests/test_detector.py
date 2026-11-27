import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from xrd.detector import BuildFormatError, UnknownRegionError, detect, load_regions


class DetectTests(unittest.TestCase):
    def test_all_known_regions(self):
        for code in load_regions():
            build = f"V14.0.5.0.TKL{code}XM"
            self.assertEqual(detect(build).code, code)

    def test_global(self):
        r = detect("V14.0.5.0.TKLMIXM")
        self.assertEqual((r.code, r.region), ("MI", "Global"))

    def test_hyperos_prefix(self):
        self.assertEqual(detect("OS1.0.5.0.UMLEUXM").code, "EU")

    def test_lowercase_and_whitespace(self):
        self.assertEqual(detect("  v14.0.5.0.tklruxm ").code, "RU")

    def test_letters_elsewhere_are_not_matched(self):
        # "MI" also appears in the device part, but only the region slot counts.
        self.assertEqual(detect("V14.0.5.0.TMIINXM").code, "IN")

    def test_unknown_region(self):
        with self.assertRaises(UnknownRegionError):
            detect("V14.0.5.0.TKLZZXM")

    def test_bad_format(self):
        for bad in ["", "hello", "V14.0.5.0", "TKLMIXM", "V14.0.5.0.TKLMIXMX", "22.2.9"]:
            with self.assertRaises(BuildFormatError, msg=bad):
                detect(bad)


if __name__ == "__main__":
    unittest.main()

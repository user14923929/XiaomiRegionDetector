"""Build number parsing and region lookup.

Xiaomi stable build numbers look like ``V14.0.5.0.TKLMIXM`` or
``OS1.0.5.0.UMLMIXM`` and end with a 7-letter tail:

    T   KL   MI   XM
    |   |    |    +-- operator/carrier code
    |   |    +------- region code   <-- what XRD extracts
    |   +------------ device code
    +---------------- Android version letter
"""

import json
import re
from pathlib import Path
from typing import Dict, NamedTuple

_BUILD_RE = re.compile(
    r"^(?:V|OS)\d+(?:\.\d+)+\.[A-Z]{3}([A-Z]{2})[A-Z]{2}$"
)


class Detection(NamedTuple):
    build: str
    code: str
    region: str


class BuildFormatError(ValueError):
    """The input is not a supported Xiaomi build number."""


class UnknownRegionError(ValueError):
    """The build number is well-formed but its region code is not known."""

    def __init__(self, code: str):
        super().__init__(f"Unknown region code: {code}")
        self.code = code


def looks_like_build(value: str) -> bool:
    """True if ``value`` has the Xiaomi build number format (region not checked)."""
    return bool(_BUILD_RE.match((value or "").strip().upper()))


def _regions_path() -> Path:
    here = Path(__file__).resolve()
    packaged = here.with_name("regions.json")  # installed wheel
    if packaged.is_file():
        return packaged
    return here.parents[3] / "core" / "regions.json"  # source checkout


def load_regions() -> Dict[str, str]:
    with open(_regions_path(), encoding="utf-8") as fh:
        return json.load(fh)


def detect(build: str, regions: Dict[str, str] = None) -> Detection:
    """Return the region for ``build`` or raise a ValueError subclass."""
    cleaned = (build or "").strip().upper()
    match = _BUILD_RE.match(cleaned)
    if not match:
        raise BuildFormatError(
            f"Unsupported build number format: {build!r}. "
            "Expected something like V14.0.5.0.TKLMIXM."
        )
    code = match.group(1)
    table = regions if regions is not None else load_regions()
    if code not in table:
        raise UnknownRegionError(code)
    return Detection(cleaned, code, table[code])

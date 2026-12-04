
"""Normalize dimensional units in CAD requests."""

import re
from decimal import Decimal


# Conversion factors to millimeters
UNIT_FACTORS = {
    "mm": Decimal("1"),
    "cm": Decimal("10"),
    "m": Decimal("1000")
}


def convert_to_mm(value: str, unit: str) -> Decimal:
    """Convert a dimensional value to millimeters."""

    unit = unit.lower()

    if unit not in UNIT_FACTORS:
        raise ValueError(f"Unsupported unit: {unit}")

    numeric_value = Decimal(value)

    return numeric_value * UNIT_FACTORS[unit]


def normalize_units(prompt: str) -> str:
    """Convert explicit metric dimensions in text to millimeters."""

    pattern = r"(?<![\w.])([+-]?\d+(?:\.\d+)?)\s*(mm|cm|m)\b"

    def replace_dimension(match: re.Match) -> str:

        value = match.group(1)
        unit = match.group(2)

        converted = convert_to_mm(value, unit)

        formatted = format(converted.normalize(), "f")

        return f"{formatted} mm"

    return re.sub(
        pattern,
        replace_dimension,
        prompt,
        flags=re.IGNORECASE
    )

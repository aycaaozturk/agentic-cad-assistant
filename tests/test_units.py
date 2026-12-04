
"""Test deterministic dimensional unit conversion."""

from src.unit_converter import normalize_units


TEST_CASES = [
    ("15 cm", "150 mm"),
    ("8 cm", "80 mm"),
    ("0.5 cm", "5 mm"),
    ("0.8 cm", "8 mm"),
    ("1.2 cm", "12 mm"),
    ("0.25 cm", "2.5 mm"),
    ("0.2 m", "200 mm"),
    ("150 mm", "150 mm"),
    ("12cm", "120 mm"),
    ("5 CM", "50 mm"),
    ("four holes", "four holes"),
    ("-2 cm", "-20 mm"),
    (
        "Create a 15 cm long plate with 0.8 cm holes.",
        "Create a 150 mm long plate with 8 mm holes."
    )
]


for original, expected in TEST_CASES:

    result = normalize_units(original)

    assert result == expected, (
        f"Expected: {expected}, got: {result}"
    )

    print(f"PASS: {original} -> {result}")


print(f"\nAll {len(TEST_CASES)} tests passed.")

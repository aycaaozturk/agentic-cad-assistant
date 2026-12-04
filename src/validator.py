
"""Validate generated CAD models against design requirements."""

import math

# report: form the evaluation report from solidcraft_client.py
# expected: custumer requirement

def get_dimensions(report: dict) -> list[float]:
    """Extract dimensions from the bounding box."""
      # for example: 100mm, 10mm, 6mm

    bbox = report["bodies"][0]["bbox"]

    return [
        maximum - minimum
        for minimum, maximum in zip(
            bbox["min"], bbox["max"]
        )
    ]  # returns list of dimensions


def validate_dimensions(  # returns boolean
    report: dict,
    expected: list[float],
    tolerance: float = 0.01
) -> bool:
    """Check whether the model has the expected dimensions."""

    actual = get_dimensions(report)

    return all(
        abs(a - e) <= tolerance
        for a, e in zip(actual, expected)
    )


def calculate_expected_volume(
    length: float,
    width: float,
    thickness: float,
    hole_count: int,
    hole_diameter: float
) -> float:
    """Calculate the theoretical volume of a perforated plate."""

    plate_volume = length * width * thickness

    radius = hole_diameter / 2

    holes_volume = (
        hole_count * math.pi * radius**2 * thickness
    )

    return plate_volume - holes_volume


def validate_volume(   # returns boolean
    report: dict,
    expected_volume: float,
    tolerance: float = 0.01
) -> bool:
    """Compare measured and theoretical volume."""

    actual_volume = report["total"]["volume_mm3"]

    return abs(actual_volume - expected_volume) <= tolerance


def validate_geometry(report: dict) -> bool:
    """Check whether the model contains one closed body."""

    return (
        report["body_count"] == 1
        and report["bodies"][0]["closed"]
    )


def validate_sketches(report: dict) -> bool:
    """Check whether all sketches are solved and fully constrained."""

    return all(
        sketch["dof"] == 0
        and sketch["status"] == "solved"
        and sketch["wires_ok"]
        for sketch in report["sketches"]
    )  # checks: degrees of freedom
 #               solver status  ( if measures consistent)
#                wires ok : if lines are closed

def validate_timeline(report: dict) -> bool:
    """Check whether CAD operations completed without errors."""
    #steps: feature timeline/history

    return all(
        feature["error"] is None
        and not feature["rolled_back"]
        for feature in report["timeline"]
    )
       

def validate_holes(report: dict, expected_count: int) -> bool:
    """Check cylindrical face count for simple through-hole plates."""

    cylindrical_faces = (
        report["bodies"][0]["face_types"].get("cylinder", 0)
    )

    return cylindrical_faces == expected_count


def validate_model(report: dict, requirements: dict) -> dict:
    """Perform all validation checks."""

    #report: what ai agent created
    #requirements: what customer wanted

    expected_volume = calculate_expected_volume(
        requirements["length"],
        requirements["width"],
        requirements["thickness"],
        requirements["hole_count"],
        requirements["hole_diameter"]
    )

    checks = {
        "geometry": validate_geometry(report),
        "dimensions": validate_dimensions(
            report,
            [
                requirements["length"],
                requirements["width"],
                requirements["thickness"]
            ]
        ),
        "volume": validate_volume(report, expected_volume),
        "sketches": validate_sketches(report),
        "timeline": validate_timeline(report),
        "holes": validate_holes(
            report, requirements["hole_count"]
        )
    }

    return {
        "passed": all(checks.values()),
        "checks": checks
    }

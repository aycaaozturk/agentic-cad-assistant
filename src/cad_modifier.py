
"""Modify existing mounting plates through SolidCraft MCP."""

import math
from pathlib import Path

from src.mcp_client import connect_mcp, call_tool
from src.validator import validate_model

from src.topology_validator import validate_hole_topology


# Map user-friendly names to SolidCraft parameters.
PARAMETER_MAP = {
    "length": "d2",
    "width": "d1"
}


async def modify_plate_model(
    model_path: Path,
    output_path: Path,
    requirements: dict,
    dimension: str,
    value: float
) -> dict:
    """Modify a plate dimension and validate the result."""

    # Check supported dimensions.
    if dimension not in PARAMETER_MAP:
        raise ValueError(
            "Only length and width modification are supported."
        )

    # Check the new value.
    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(
            "The new dimension must be positive and finite."
        )

    output_path = output_path.resolve()

    if not output_path.is_relative_to(
        model_path.resolve().parent
    ):
        raise ValueError(
            "Save the modified model inside the current run directory."
        )

    if output_path.exists():
        raise FileExistsError(output_path)

    # Preserve the original requirements. make a copy
    new_requirements = requirements.copy()
    new_requirements[dimension] = value

    # Check geometric constraints before modification.
    diameter = new_requirements["hole_diameter"]
    offset = 10.0

    if value <= 2 * offset + diameter:
        raise ValueError(
            f"{dimension} must be greater than "
            f"{2 * offset + diameter} mm."
        )

    async with connect_mcp(model_path) as session:

        # Modify the corresponding SolidCraft parameter.
        modification = await call_tool(
            session,
            "set_parameter",
            {
                "name": PARAMETER_MAP[dimension],
                "value": f"{value} mm"
            }
        )

        if modification.get("errors"):
            raise RuntimeError(
                f"Parameter update failed: {modification['errors']}"
            )

        # Inspect the modified geometry.
        report = await call_tool(
            session,
            "inspect_design",
            {
                "bodies": True,
                "measure": True,
                "sketches": False,
                "timeline": True
            }
        )

        # Adapt MCP output to the existing validator.
        report["body_count"] = len(report["bodies"])

        report["total"] = {
            "volume_mm3": sum(
                body["volume_mm3"]
                for body in report["bodies"]
            ),
            "area_mm2": sum(
                body["area_mm2"]
                for body in report["bodies"]
            )
        }

        validation = validate_model(
            report,
            new_requirements
        )

        # Check the expected center of mass.
        expected_center = [
            new_requirements["length"] / 2,
            new_requirements["width"] / 2,
            new_requirements["thickness"] / 2
        ]

        bodies = report["bodies"]

        symmetry_passed = (
            len(bodies) == 1
            and len(bodies[0]["center_of_mass"]) == 3
            and all(
                abs(actual - expected) <= 0.01
                for actual, expected in zip(
                    bodies[0]["center_of_mass"],
                    expected_center
                )
            )
        )

        validation["checks"]["symmetry"] = symmetry_passed

        # Inspect cylindrical geometry in the current MCP session.
        topology = await call_tool(
            session,
            "body_topology",
            {
                "body": "Body1",
                "faces": "cylinders"
            }
        )

        # Validate detailed hole geometry.
        topology_validation = validate_hole_topology(
            topology,
            new_requirements
        )

        validation["checks"].update(
            topology_validation["checks"]
        )
        
        validation["passed"] = all(
            validation["checks"].values()
        )

        # Do not save an invalid modification.
        if not validation["passed"]:
            return {
                "status": "validation_failed",
                "validation": validation
            }

        # Save the modified model as a new file.
        await call_tool(
            session,
            "save",
            {
                "path": str(output_path)
            }
        )

        if not output_path.is_file():
            raise RuntimeError("Modified CAD file was not saved.")

        return {
            "status": "success",
            "model_path": str(output_path),
            "requirements": new_requirements,
            "validation": validation,
            "volume_mm3": report["total"]["volume_mm3"]
        }

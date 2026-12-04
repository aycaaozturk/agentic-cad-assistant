
"""Expose CAD operations as tools for the LLM agent."""

import asyncio
import math
from pathlib import Path
from uuid import uuid4

from src.mcp_client import inspect_topology
from src.topology_validator import validate_hole_topology

from src.cad_modifier import modify_plate_model
from src.cad_generator import generate_plate_design
from src.solidcraft_client import generate_model, evaluate_model
from src.validator import (
    validate_model,
    calculate_expected_volume
)


# CADTools: actual Python tool implementations
# TOOLS: tool definitions provided to the LLM


BASE_DIR = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = BASE_DIR / "examples"
OUTPUTS_DIR = BASE_DIR / "outputs"


class CADTools:

    def __init__(self):

        self.requirements = None
        self.model_path = None
        self.report = None
        self.validation = None

        self.run_dir = OUTPUTS_DIR / f"run_{uuid4().hex[:8]}"

    def generate_plate(
        self,
        length: float,
        width: float,
        thickness: float,
        hole_count: int,
        hole_diameter: float
    ) -> dict:
        """Generate a rectangular mounting plate."""

        requirements = {
            "length": length,
            "width": width,
            "thickness": thickness,
            "hole_count": hole_count,
            "hole_diameter": hole_diameter
        }

        for key, value in requirements.items():

            if (
                type(value) not in (int, float)
                or not math.isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"Invalid value for {key}")

        if type(hole_count) is not int:
            raise ValueError("Hole count must be an integer.")

        # Do not silently change previously accepted requirements.
        if (
            self.requirements is not None
            and requirements != self.requirements
        ):
            raise ValueError(
                "Changing design requirements is not allowed "
                "within this run."
            )

        self.requirements = requirements
        self.model_path = None
        self.report = None
        self.validation = None

        design_path = generate_plate_design(
            EXAMPLES_DIR / "mounting_plate.json",
            self.run_dir / "plate.json",
            requirements
        )

        self.model_path = generate_model(
            design_path,
            self.run_dir / "plate.sc"
        )

        return {
            "status": "success",
            "model_path": str(self.model_path),
            "requirements": self.requirements
        }

    def inspect_model(self) -> dict:
        """Inspect the generated CAD model."""

        if self.model_path is None:
            raise ValueError("No CAD model has been generated.")

        self.report = evaluate_model(self.model_path)

        return self.report

    # def validate_design(self) -> dict:
    #     """Validate the model against its design requirements."""

    #     if self.model_path is None:
    #         raise ValueError("No CAD model has been generated.")

    #     if self.report is None:
    #         self.report = evaluate_model(self.model_path)

    #     self.validation = validate_model(
    #         self.report,
    #         self.requirements
    #     )

    #     # Check symmetry of the mounting plate.
    #     expected_center = [
    #         self.requirements["length"] / 2,
    #         self.requirements["width"] / 2,
    #         self.requirements["thickness"] / 2
    #     ]

    #     bodies = self.report["bodies"]

    #     symmetry_passed = (
    #         len(bodies) == 1
    #         and len(bodies[0].get("center_of_mass", [])) == 3
    #         and all(
    #             abs(actual - expected) <= 0.01
    #             for actual, expected in zip(
    #                 bodies[0]["center_of_mass"],
    #                 expected_center
    #             )
    #         )
    #     )

    #     self.validation["checks"]["symmetry"] = symmetry_passed

    #     self.validation["passed"] = all(
    #         self.validation["checks"].values()
    #     )

    #     return self.validation



    def validate_design(self) -> dict:
        """Validate the model against its design requirements."""

        if self.model_path is None:
            raise ValueError("No CAD model has been generated.")

        if self.report is None:
            self.report = evaluate_model(self.model_path)

        # Basic geometric validation.
        self.validation = validate_model(
            self.report,
            self.requirements
        )

        # Check symmetry.
        expected_center = [
            self.requirements["length"] / 2,
            self.requirements["width"] / 2,
            self.requirements["thickness"] / 2
        ]

        bodies = self.report["bodies"]

        symmetry_passed = (
            len(bodies) == 1
            and len(bodies[0].get("center_of_mass", [])) == 3
            and all(
                abs(actual - expected) <= 0.01
                for actual, expected in zip(
                    bodies[0]["center_of_mass"],
                    expected_center
                )
            )
        )

        self.validation["checks"]["symmetry"] = symmetry_passed

        # Detailed topology validation through MCP.
        try:

            topology = asyncio.run(
                inspect_topology(self.model_path)
            )

            topology_validation = validate_hole_topology(
                topology,
                self.requirements
            )

            self.validation["checks"].update(
                topology_validation["checks"]
            )

        except Exception as error:

            self.validation["checks"].update({
                "hole_positions": False,
                "hole_diameters": False,
                "hole_depths": False
            })

            self.validation["topology_error"] = str(error)

        # Calculate the final validation result.
        self.validation["passed"] = all(
            self.validation["checks"].values()
        )

        return self.validation


    def calculate_volume(
        self,
        length: float,
        width: float,
        thickness: float,
        hole_count: int,
        hole_diameter: float
    ) -> dict:
        """Calculate the theoretical plate volume."""

        volume = calculate_expected_volume(
            length=length,
            width=width,
            thickness=thickness,
            hole_count=hole_count,
            hole_diameter=hole_diameter
        )

        return {
            "volume": round(volume, 2),
            "unit": "mm³"
        }

    def modify_plate(
        self,
        dimension: str,
        value: float
    ) -> dict:
        """Modify an existing plate through SolidCraft MCP."""

        if self.model_path is None or self.requirements is None:
            raise ValueError(
                "No CAD model has been generated yet."
            )

        # Create a unique output path.
        output_path = (
            self.run_dir /
            f"modified_plate_{uuid4().hex[:8]}.sc"
        )

        # Execute the asynchronous MCP workflow.
        result = asyncio.run(
            modify_plate_model(
                model_path=self.model_path,
                output_path=output_path,
                requirements=self.requirements,
                dimension=dimension,
                value=value
            )
        )

        # Update the agent state only after successful validation.
        if result["status"] == "success":

            self.model_path = Path(result["model_path"])
            self.requirements = result["requirements"]
            self.validation = result["validation"]

            # Invalidate the cached report of the previous model.
            self.report = None

        return result


PLATE_PARAMETERS = {
    "type": "object",
    "properties": {
        "length": {
            "type": "number",
            "description": "Plate length in mm"
        },
        "width": {
            "type": "number",
            "description": "Plate width in mm"
        },
        "thickness": {
            "type": "number",
            "description": "Plate thickness in mm"
        },
        "hole_count": {
            "type": "integer",
            "description": "Number of through holes"
        },
        "hole_diameter": {
            "type": "number",
            "description": "Hole diameter in mm"
        }
    },
    "required": [
        "length",
        "width",
        "thickness",
        "hole_count",
        "hole_diameter"
    ]
}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_plate",
            "description": (
                "Generate a rectangular CAD mounting plate "
                "with exactly four through holes. "
                "Hole centers are 10 mm from the edges."
            ),
            "parameters": PLATE_PARAMETERS
        }
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_model",
            "description": (
                "Inspect the currently generated CAD model "
                "and return its geometric properties."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "validate_design",
            "description": (
                "Validate the currently generated CAD model "
                "against the stored design requirements."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_volume",
            "description": (
                "Calculate the theoretical volume of a "
                "rectangular plate with through holes "
                "without generating a CAD model."
            ),
            "parameters": PLATE_PARAMETERS
        }
    },
    {
        "type": "function",
        "function": {
            "name": "modify_plate",
            "description": (
                "Modify the length or width of the existing "
                "mounting plate through SolidCraft MCP. "
                "Preserve all other design requirements. "
                "Validate and save the modified model."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "enum": ["length", "width"],
                        "description": (
                            "The dimension to modify."
                        )
                    },
                    "value": {
                        "type": "number",
                        "description": (
                            "The new dimension in millimeters."
                        )
                    }
                },
                "required": [
                    "dimension",
                    "value"
                ],
                "additionalProperties": False
            }
        }
    }
]

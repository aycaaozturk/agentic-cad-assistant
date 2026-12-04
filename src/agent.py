
"""Orchestrate natural language to CAD generation."""

import json
from pathlib import Path

from src.llm_client import extract_requirements
from src.cad_generator import generate_plate_design
from src.solidcraft_client import generate_model, evaluate_model
from src.validator import validate_model



BASE_DIR = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = BASE_DIR / "examples"
OUTPUTS_DIR = BASE_DIR / "outputs"


# OUTPUT: design requieremnts, model path, validation results

def run_agent(prompt: str) -> dict:   # user requierement as input  "create a .. with ..mm"
    """Generate and validate a CAD model from natural language."""

    # Step 1: Extract requirements using the LLM
    print("\n[1/5] Extracting design requirements...")

    requirements = extract_requirements(prompt)

    print(json.dumps(requirements, indent=2))

    # Step 2: Check extracted requirements
    # checks if everythin needed present
    required_fields = [
        "length",
        "width",
        "thickness",
        "hole_count",
        "hole_diameter"
    ]

    missing = [
        field for field in required_fields
        if requirements.get(field) is None
    ]

    if missing:
        return {
            "status": "missing_requirements",
            "missing": missing,
            "requirements": requirements
        }

    for field in required_fields:
        value = requirements[field]

        if type(value) not in (int, float):
            raise ValueError(
                f"Invalid numeric value for {field}: {value}"
            )

    # Step 3: Generate design JSON
    print("\n[2/5] Generating CAD design...")

    design_path = generate_plate_design(
        EXAMPLES_DIR / "mounting_plate.json",
        OUTPUTS_DIR / "agent_plate.json",
        requirements
    )

    # Step 4: Generate CAD model
    print("\n[3/5] Building CAD model...")

    model_path = generate_model(
        design_path,
        OUTPUTS_DIR / "agent_plate.sc"
    )

    # Step 5: Evaluate geometry
    # measures the values
    print("\n[4/5] Evaluating geometry...")

    report = evaluate_model(model_path)

    report_path = OUTPUTS_DIR / "agent_evaluation.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    # Step 6: Validate model
    # compares values and requirement values
    print("\n[5/5] Validating CAD model...")

    validation = validate_model(report, requirements)

    result = {
        "status": (
            "success" if validation["passed"]
            else "validation_failed"
        ),
        "requirements": requirements,
        "model_path": str(model_path),
        "validation": validation
    }

    # Save final result
    result_path = OUTPUTS_DIR / "agent_result.json"

    with result_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)

    return result

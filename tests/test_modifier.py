
"""Test validated CAD modification through MCP."""

import asyncio
import json
from pathlib import Path

from src.cad_modifier import modify_plate_model
from tests.fixture_utils import prepare_fixture


BASE_DIR = Path(__file__).resolve().parent.parent

# MODEL_PATH = (
#     BASE_DIR / "outputs" / "run_74a59db6" / "plate.sc"
# )

# OUTPUT_PATH = MODEL_PATH.parent / "modified_plate.sc"

MODEL_PATH = prepare_fixture("parametric_plate.sc")
OUTPUT_PATH = MODEL_PATH.parent / "modified_plate.sc"

requirements = {
    "length": 150,
    "width": 90,
    "thickness": 6,
    "hole_count": 4,
    "hole_diameter": 12
}


async def main():

    result = await modify_plate_model(
        model_path=MODEL_PATH,
        output_path=OUTPUT_PATH,
        requirements=requirements,
        dimension="length",
        value=200
    )

    print("\nModification result:")

    print(json.dumps(
        result,
        indent=2,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    asyncio.run(main())

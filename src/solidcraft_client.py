
"""Interface between Python and the SolidCraft CLI."""

import subprocess  # to run terminal commands
import json
from pathlib import Path


def run_command(args: list[str]) -> str:
    """Execute a SolidCraft CLI command and return its output."""
    # communication with solidcraft cli

    # input: cli commands

    result = subprocess.run(      # returns a completedProcess object
        ["solidcraft-cli", *args],  # commands
        capture_output=True,
        text=True,                 # take output as String
        encoding="utf-8",
        timeout=60
    )   

    if result.returncode != 0:
        raise RuntimeError(
            f"SolidCraft command failed: {result.stderr}"
        )

    return result.stdout  # returns SolidCraft output as string


def generate_model(input_path: Path, output_path: Path) -> Path:
    """Generate a CAD model from a JSON design file."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    run_command([      # runs solidCarft command
        "run",
        str(input_path),  # /../..json
        "--save",
        str(output_path)
    ])
    # example: solidcraft-cli run designs/bracket.json --save models/bracket.solidcraft

    return output_path


def evaluate_model(model_path: Path) -> dict:
    """Evaluate a CAD model and return its geometric properties."""

    output = run_command([
        "eval",
        str(model_path)
    ])

    return json.loads(output)

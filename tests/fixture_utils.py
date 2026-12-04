"""Prepare CAD test fixtures in isolated output directories."""

import shutil
from pathlib import Path
from uuid import uuid4


BASE_DIR = Path(__file__).resolve().parent.parent
FIXTURE_DIR = BASE_DIR / "tests" / "fixtures"
OUTPUTS_DIR = BASE_DIR / "outputs"


def prepare_fixture(filename: str) -> Path:
    """Copy a test fixture into an isolated test directory."""

    source = FIXTURE_DIR / filename

    if not source.is_file():
        raise FileNotFoundError(source)

    run_dir = OUTPUTS_DIR / f"test_{uuid4().hex[:8]}"
    run_dir.mkdir(parents=True, exist_ok=True)

    destination = run_dir / filename

    shutil.copy2(source, destination)

    return destination


"""Test natural language requirement extraction."""

import json

from src.llm_client import extract_requirements


prompt = """
Create a mounting plate that is 150 mm long,
90 mm wide and 6 mm thick,
with four holes of 12 mm diameter.
"""

requirements = extract_requirements(prompt)

print(json.dumps(requirements, indent=2))

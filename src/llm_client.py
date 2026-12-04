
"""Extract CAD design requirements using a local LLM."""

import json
import urllib.request


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:4b"



SYSTEM_PROMPT = """
You are a CAD design assistant.

Extract design requirements for a rectangular mounting plate
from the user's request.

Return a JSON object with exactly these fields:

- length: plate length in mm
- width: plate width in mm
- thickness: plate thickness in mm
- hole_count: number of holes
- hole_diameter: hole diameter in mm

All dimensions must be in millimeters.

Unit conversion rules:
- 1 mm = 1 mm
- 1 cm = 10 mm
- 1 m = 1000 mm

Examples:
- 15 cm = 150 mm
- 8 cm = 80 mm
- 0.5 cm = 5 mm
- 0.8 cm = 8 mm
- 1.2 cm = 12 mm
- 0.1 cm = 1 mm

For centimeters, multiply the numerical value by 10.
Do not remove decimal points before converting units.

Do not invent missing values.
Use null if a requirement is missing.

Return only JSON.
"""



def extract_requirements(prompt: str) -> dict:
    """Convert a natural language request into CAD requirements."""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "format": "json",
        "think": False,
        "options": {
            "temperature": 0
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        request, timeout=180
    ) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    content = result["message"]["content"]

    requirements = json.loads(content)

    return requirements


def chat_with_tools(       # gives chat history and list of tool to the LLM
    messages: list[dict],
    tools: list[dict]
) -> dict:
    """Send a conversation and available tools to the LLM."""

    # we tell llm what user wants and whats available

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0
        }
    }

    request = urllib.request.Request(      # send request to ollama api
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        request, timeout=600
    ) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    return result["message"]  


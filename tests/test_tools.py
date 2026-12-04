"""Test native LLM tool calling."""

import json

from src.llm_client import chat_with_tools
from src.validator import calculate_expected_volume


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_expected_volume",
            "description": (
                "Calculate the volume in cubic millimeters "
                "of a rectangular plate with through holes."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "length": {"type": "number"},
                    "width": {"type": "number"},
                    "thickness": {"type": "number"},
                    "hole_count": {"type": "integer"},
                    "hole_diameter": {"type": "number"}
                },
                "required": [
                    "length",
                    "width",
                    "thickness",
                    "hole_count",
                    "hole_diameter"
                ]
            }
        }
    }
]


messages = [
    {
        "role": "system",
        "content": (
            "You are a CAD assistant. "
            "Use the available tool to calculate volumes. "
            "Do not calculate volumes yourself. "
            "After receiving the tool result, report it "
            "to the user without recalculating it."
        )
    },
    {
        "role": "user",
        "content": (
            "Calculate the volume of a 100 mm long, "
            "60 mm wide and 5 mm thick plate "
            "with four through holes of 8 mm diameter."
        )
    }
]


# Ask the LLM which tool to use.
message = chat_with_tools(messages, TOOLS)

print("\nLLM response:")
print(json.dumps(message, indent=2))


# Add the LLM's tool request to the conversation.
messages.append(message)


# Execute the selected tools.
tool_calls = message.get("tool_calls", [])

if not tool_calls:
    raise RuntimeError("The LLM did not request a tool.")


for call in tool_calls:

    function = call["function"]

    name = function["name"]
    arguments = function["arguments"]

    print("\nSelected tool:", name)
    print("Arguments:", arguments)

    if name == "calculate_expected_volume":

        result = calculate_expected_volume(**arguments)

        print(f"\nTool result: {result:.2f} mm³")

    else:
        raise ValueError(f"Unknown tool: {name}")

    # Add the tool result to the conversation.
    messages.append({
        "role": "tool",
        "tool_name": name,
        "content": f"{result:.2f} mm³"
    })


# Send the updated conversation back to the LLM.
final_response = chat_with_tools(messages, TOOLS)

print("\nFinal LLM response:")
print(final_response["content"])

if final_response.get("tool_calls"):
    print("\nThe LLM requested another tool call.")
"""Run an interactive agentic CAD workflow."""

import json
import time
from urllib.error import URLError

from src.llm_client import chat_with_tools
from src.cad_tools import CADTools, TOOLS
from src.unit_converter import normalize_units


MAX_STEPS = 8
MAX_RETRIES = 2
RETRY_DELAY = 2


SYSTEM_PROMPT = """
You are a CAD engineering assistant.

Use the available tools to fulfill the user's request.

Rules:
- Select tools according to the user's goal.
- Do not invent missing design requirements.
- Ask the user if required information is missing.
- Remember requirements from previous conversation turns.
- Combine new information with previously provided information.
- Do not ask again for information already provided.

- All tool dimensions must be in millimeters.
- Explicit metric dimensions are preprocessed by Python.
- Preserve the normalized numerical values.
- Do not perform additional unit conversions.
- Ask for clarification if dimensional units are ambiguous.

- Do not perform volume calculations yourself.
- If the user requests only a volume calculation,
  do not generate a CAD model.

- Generated models must be validated before completion.
- Use tool results to decide your next action.
- Never change user requirements to avoid validation errors.
- Do not claim success if validation fails.

- Use modify_plate when the user explicitly requests
  a change to an existing plate.
- Do not generate a new plate when the user only wants
  to modify an existing plate.
- Only length and width modifications are supported.
- Preserve all requirements that the user did not
  explicitly request to change.
- The modify_plate tool expects the new absolute dimension,
  not the amount by which the dimension should change.
- The modify_plate tool accepts exactly two arguments:
  dimension and value.
- The modify_plate tool already performs validation
  and saves the modified model.
- If modification fails, explain the failure and
  preserve the previous valid model.
- Never claim that an unsuccessful modification
  has been applied.
- After a successful modification, use the updated
  model and requirements for subsequent requests.
- Do not modify dimensions without an explicit user request.

- Report errors honestly.
- If model generation fails, do not claim that a new
  model has been successfully created.
- Explain errors using the actual tool feedback.
- Do not invent alternative dimensions.
- Explain unsupported design requirements clearly.
- Ask for confirmation before changing requirements,
  unless the user has already explicitly requested the change.

- Treat engineering constraints returned by tools as authoritative.
- Respect strict inequalities in tool feedback.
- Do not suggest values that violate tool constraints.
- Do not suggest design changes unless their feasibility
  has been verified.
- If a request is unsupported, explain the limitation
  and ask the user for revised requirements.

- The inspect_model and validate_design tools take no arguments.
- Hole positions, diameters and depths are validated
  within a numerical tolerance.
- Report only validation checks that actually passed.
- Do not claim 100 percent engineering compliance.
- Do not claim that a model is manufacturing-ready.
- Geometric validation does not include structural analysis,
  material suitability or manufacturing feasibility.

- Stop calling tools when the task is completed.
- Keep your final answer concise.

- MCP stands for Model Context Protocol.
- MCP is a standardized protocol for connecting
  AI applications to external tools and systems.
- In this project, MCP is used to communicate
  with the SolidCraft MCP server.

- The current CAD state is informational context,
  not a set of tool arguments.
- Never pass the current CAD state as tool arguments.
- Call inspect_model with exactly {}.
- Call validate_design with exactly {}.

- Do not repeat a successful tool call if the CAD
  state has not changed.
- If inspection and validation have already succeeded,
  stop calling tools and provide the final answer.

- For general conceptual questions, answer directly
  without calling CAD tools.
- If you are unsure about a factual answer,
  state your uncertainty instead of inventing information.


"""


def chat_with_retry(messages: list) -> dict:
    """Retry temporary LLM connection failures."""

    for attempt in range(MAX_RETRIES + 1):

        try:

            return chat_with_tools(messages, TOOLS)

        except (TimeoutError, ConnectionError, URLError) as error:

            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"LLM connection failed: {error}"
                ) from error

            print(
                f"\nLLM connection problem: {error}"
            )

            print(
                f"Retry {attempt + 1}/{MAX_RETRIES}..."
            )

            time.sleep(RETRY_DELAY)


def clean_answer(content: str) -> str:
    """Remove unwanted response formatting tags."""

    return (
        (content or "")
        .rsplit("</think>", 1)[-1]
        .replace("<response>", "")
        .replace("</response>", "")
        .strip()
    )


def summarize_tool_result(
    name: str,
    result: dict
) -> dict:
    """Reduce inspection output sent to the LLM."""

    # Preserve error information.
    if result.get("status") in (
        "error",
        "failed",
        "validation_failed"
    ):
        return result

    # Other tools already return relatively small results.
    if name != "inspect_model":
        return result

    bodies = []

    for body in result.get("bodies", []):

        bbox = body.get("bbox", {})

        dimensions = None

        if "min" in bbox and "max" in bbox:

            dimensions = [
                maximum - minimum
                for minimum, maximum in zip(
                    bbox["min"],
                    bbox["max"]
                )
            ]

        bodies.append({
            "name": body.get("name"),
            "dimensions_mm": dimensions,
            "volume_mm3": body.get("volume_mm3"),
            "area_mm2": body.get("area_mm2"),
            "center_of_mass": body.get("center_of_mass"),
            "closed": body.get("closed"),
            "faces": body.get("faces"),
            "face_types": body.get("face_types"),
            "edges": body.get("edges"),
            "vertices": body.get("vertices"),
            "mass_g": body.get("mass_g"),
            "material": body.get("material")
        })

    return {
        "body_count": result.get("body_count"),
        "bodies": bodies,
        "total": result.get("total"),
        "params": result.get("params", []),
        "sketches": [
            {
                "name": sketch.get("name"),
                "status": sketch.get("status"),
                "dof": sketch.get("dof"),
                "wires_ok": sketch.get("wires_ok")
            }
            for sketch in result.get("sketches", [])
        ],
        "timeline": [
            {
                "name": feature.get("name"),
                "type": feature.get("type"),
                "error": feature.get("error"),
                "warning": feature.get("warning"),
                "suppressed": feature.get("suppressed"),
                "rolled_back": feature.get("rolled_back")
            }
            for feature in result.get("timeline", [])
        ]
    }


def tool_failed(result: dict) -> bool:
    """Determine whether a tool operation failed."""

    return (
        result.get("status") in (
            "error",
            "validation_failed",
            "failed"
        )
        or result.get("passed") is False
    )


class CADAgent:
    """Maintain an interactive CAD agent session."""

    def __init__(self):

        # Persistent CAD state.
        self.cad = CADTools()

        # Available tools.
        self.available_functions = {
            "generate_plate": self.cad.generate_plate,
            "inspect_model": self.cad.inspect_model,
            "validate_design": self.cad.validate_design,
            "calculate_volume": self.cad.calculate_volume,
            "modify_plate": self.cad.modify_plate
        }

        # Persistent conversation history.
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Full tool execution history.
        self.history = []

    def record_tool(
        self,
        turn_history: list,
        step: int,
        name: str,
        arguments: dict,
        result: dict,
        automatic: bool = False,
        cached: bool = False
    ) -> None:
        """Store a tool execution in both histories."""

        entry = {
            "step": step,
            "tool": name,
            "arguments": arguments,
            "result": result,
            "automatic": automatic,
            "cached": cached
        }

        self.history.append(entry)
        turn_history.append(entry)

    def build_result(
        self,
        status: str,
        answer: str,
        turn_history: list
    ) -> dict:
        """Build a consistent agent response."""

        return {
            "status": status,
            "answer": answer,
            "model_path": (
                str(self.cad.model_path)
                if self.cad.model_path is not None
                else None
            ),
            "validation": self.cad.validation,
            "history": turn_history
        }

    def finish(
        self,
        status: str,
        answer: str,
        turn_history: list
    ) -> dict:
        """Store the final answer and return the turn result."""

        self.messages.append({
            "role": "assistant",
            "content": answer
        })

        return self.build_result(
            status,
            answer,
            turn_history
        )

    def get_current_state(self) -> dict:
        """Return the current authoritative CAD state."""

        return {
            "model_exists": self.cad.model_path is not None,
            "model_path": (
                str(self.cad.model_path)
                if self.cad.model_path is not None
                else None
            ),
            "requirements": self.cad.requirements,
            "validation": self.cad.validation
        }

    def run(self, prompt: str) -> dict:
        """Process one user message in the current session."""

        normalized_prompt = normalize_units(prompt)

        print("\nOriginal request:")
        print(prompt)

        print("\nNormalized request:")
        print(normalized_prompt)

        self.messages.append({
            "role": "user",
            "content": normalized_prompt
        })

        turn_history = []

        for step in range(MAX_STEPS):

            print(
                f"\n[Agent step {step + 1}/{MAX_STEPS}]"
            )

            # Provide the current CAD state to the LLM.
            current_state = {
                "role": "system",
                "content": (
                    "Current authoritative CAD state:\n"
                    + json.dumps(
                        self.get_current_state(),
                        ensure_ascii=False
                    )
                )
            }

            messages = [
                self.messages[0],
                current_state,
                *self.messages[1:]
            ]

            # Ask the LLM to decide its next action.
            try:

                message = chat_with_retry(messages)

            except Exception as error:

                return self.finish(
                    "llm_error",
                    (
                        f"LLM communication failed: {error}\n"
                        "The request could not be completed. "
                        "Inspect the current CAD state before retrying."
                    ),
                    turn_history
                )

            tool_calls = message.get("tool_calls", [])

            # No tool calls means the LLM wants to finish.
            if not tool_calls:

                answer = clean_answer(
                    message.get("content", "")
                )

                # Check the latest generation/modification attempt.
                design_calls = [
                    entry
                    for entry in turn_history
                    if entry["tool"] in (
                        "generate_plate",
                        "modify_plate"
                    )
                ]

                if design_calls:

                    latest = design_calls[-1]
                    result = latest["result"]

                    if tool_failed(result):

                        error_message = result.get(
                            "error",
                            "The requested design operation "
                            "failed validation."
                        )

                        return self.finish(
                            "failed",
                            (
                                f"Design operation failed: "
                                f"{error_message}\n"
                                "The requested change was "
                                "not successfully completed."
                            ),
                            turn_history
                        )

                # Enforce validation independently of the LLM.
                if self.cad.model_path is not None:

                    if self.cad.validation is None:

                        print(
                            "\nRunning automatic validation..."
                        )

                        try:

                            result = self.cad.validate_design()

                        except Exception as error:

                            result = {
                                "status": "error",
                                "error": str(error)
                            }

                        self.record_tool(
                            turn_history=turn_history,
                            step=step + 1,
                            name="validate_design",
                            arguments={},
                            result=result,
                            automatic=True
                        )

                        print(json.dumps(
                            result,
                            indent=2,
                            ensure_ascii=False
                        ))

                        if tool_failed(result):

                            return self.finish(
                                "validation_failed",
                                (
                                    "Automatic CAD validation "
                                    "did not pass."
                                ),
                                turn_history
                            )

                    if (
                        self.cad.validation is None
                        or not self.cad.validation.get("passed")
                    ):

                        return self.finish(
                            "validation_failed",
                            "CAD model failed validation.",
                            turn_history
                        )

                # Determine the current turn status.
                if not turn_history:

                    # No tool was called. This may be an
                    # explanation, clarification or repeated request.
                    status = "answered"

                elif tool_failed(
                    turn_history[-1]["result"]
                ):

                    status = "failed"

                    answer = (
                        "The last tool operation failed: "
                        + str(
                            turn_history[-1]["result"].get(
                                "error",
                                "Validation failed."
                            )
                        )
                    )

                else:

                    status = "success"

                # Use a deterministic final message after
                # successful CAD generation or modification.
                if (
                    status == "success"
                    and design_calls
                    and self.cad.requirements is not None
                    and self.cad.validation is not None
                    and self.cad.validation.get("passed")
                ):

                    requirements = self.cad.requirements
                    checks = self.cad.validation["checks"]

                    passed = sum(
                        bool(value)
                        for value in checks.values()
                    )

                    operation = (
                        "modified"
                        if design_calls[-1]["tool"] == "modify_plate"
                        else "generated"
                    )

                    answer = (
                        f"CAD model successfully {operation} "
                        "and geometrically validated.\n"
                        f"Length: {requirements['length']} mm\n"
                        f"Width: {requirements['width']} mm\n"
                        f"Thickness: {requirements['thickness']} mm\n"
                        f"Holes: {requirements['hole_count']}\n"
                        f"Hole diameter: "
                        f"{requirements['hole_diameter']} mm\n"
                        f"Validation: {passed}/{len(checks)} "
                        "checks passed.\n"
                        "Structural and manufacturing feasibility "
                        "have not been evaluated."
                    )

                return self.finish(
                    status,
                    answer,
                    turn_history
                )

            # Preserve assistant tool calls.
            self.messages.append({
                "role": "assistant",
                "content": clean_answer(
                    message.get("content", "")
                ),
                "tool_calls": tool_calls
            })

            # Execute selected tools.
            for call in tool_calls:

                function = call.get("function", {})

                name = function.get("name", "")
                arguments = function.get("arguments", {})

                print("Selected tool:", name)
                print("Arguments:", arguments)

                cached = False

                try:

                    if name not in self.available_functions:

                        raise ValueError(
                            f"Unknown tool: {name}"
                        )

                    if not isinstance(arguments, dict):

                        raise ValueError(
                            "Tool arguments must be a JSON object."
                        )

                    if (
                        name in (
                            "inspect_model",
                            "validate_design"
                        )
                        and arguments
                    ):

                        raise ValueError(
                            f"{name} does not accept arguments. "
                            "Use an empty JSON object: {}."
                        )

                    # Reuse successful read-only results within this turn.
                    cached_result = None

                    if name in ("inspect_model", "validate_design"):

                        for previous in reversed(turn_history):

                            # A design operation may invalidate older results.
                            if previous["tool"] in (
                                "generate_plate", "modify_plate"
                            ):
                                break

                            if (
                                previous["tool"] == name
                                and previous["arguments"] == arguments
                                and not tool_failed(previous["result"])
                            ):
                                cached_result = previous["result"]
                                break

                    if cached_result is not None:

                        print("Reusing previous tool result.")
                        result = cached_result
                        cached = True

                    else:

                        result = self.available_functions[name](
                            **arguments
                        )

                except Exception as error:

                    result = {
                        "status": "error",
                        "error": str(error)
                    }

                print("Tool result:")

                print(json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False
                ))

                # Store the full result for debugging.
                self.record_tool(
                    turn_history=turn_history,
                    step=step + 1,
                    name=name,
                    arguments=arguments,
                    result=result,
                    cached=cached
                )

                # Return a compact result to the LLM.
                compact_result = summarize_tool_result(
                    name,
                    result
                )

                self.messages.append({
                    "role": "tool",
                    "tool_name": name,
                    "content": json.dumps(
                        compact_result,
                        ensure_ascii=False
                    )
                })

        return self.finish(
            "max_steps_reached",
            "Agent reached the maximum number of steps. "
            "The request may be incomplete.",
            turn_history
        )


def run_agentic(prompt: str) -> dict:
    """Run the agent in single-turn mode."""

    agent = CADAgent()

    return agent.run(prompt)

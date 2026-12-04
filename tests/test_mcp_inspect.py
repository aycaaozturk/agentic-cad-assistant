
"""Inspect an existing CAD model through MCP."""

import asyncio
import json
import shutil
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from tests.fixture_utils import prepare_fixture


BASE_DIR = Path(__file__).resolve().parent.parent

# MODEL_PATH = (
#     BASE_DIR / "outputs" / "run_a69de3bc" / "plate.sc"
# )

MODEL_PATH = prepare_fixture("original_plate.sc")

async def main():

    # Find the SolidCraft executable.
    executable = shutil.which("solidcraft-cli")

    if executable is None:
        raise RuntimeError("SolidCraft CLI was not found.")

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(MODEL_PATH)

    # Start the MCP server with an existing CAD model.
    server_params = StdioServerParameters(
        command=executable,
        args=[
            "mcp",
            "--headless",
            "--structured",
            "--compact",
            "--in", str(MODEL_PATH),
            "--allow-path", str(BASE_DIR / "outputs"),
            "--require-allow-path"
        ]
    )

    print("Starting SolidCraft MCP server...")

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP connection established.")
            print("\nInspecting CAD model...")

            # Call the SolidCraft inspection tool through MCP.
            response = await session.call_tool(
                "inspect_design",
                arguments={
                    "bodies": True,
                    "measure": True,
                    "sketches": False,
                    "timeline": True
                }
            )

            if response.isError:
                raise RuntimeError(
                    f"MCP tool failed: {response.content}"
                )

            # Extract structured tool output.
            data = response.structuredContent

            if data is None:
                data = response.model_dump(mode="json")

            print("\nInspection result:")

            print(json.dumps(
                data,
                indent=2,
                ensure_ascii=False
            ))

            # Save the inspection result.
            report_path = (
                MODEL_PATH.parent / "mcp_inspection.json"
            )

            with report_path.open(
                "w", encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            print("\nReport saved:", report_path)


if __name__ == "__main__":
    asyncio.run(main())

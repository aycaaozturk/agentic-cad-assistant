
"""Test CAD parameter modification through MCP."""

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

# MODEL_PATH = (
#     BASE_DIR / "outputs" / "run_74a59db6" / "plate.sc"
# )
MODEL_PATH = prepare_fixture("parametric_plate.sc")

async def main():

    executable = shutil.which("solidcraft-cli")

    if executable is None:
        raise RuntimeError("SolidCraft CLI was not found.")

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(MODEL_PATH)

    server_params = StdioServerParameters(
    command=executable,
    args=[
        "mcp",
        "--headless",
        "--structured",
        "--compact",
        "--all-tools",
        "--in", str(MODEL_PATH),
        "--allow-path", str(BASE_DIR / "outputs"),
        "--require-allow-path"
    ]
)

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP connection established.")

            # Inspect the original model.
            before = await session.call_tool(
                "inspect_design",
                arguments={
                    "sketches": False
                }
            )

            if before.isError:
                raise RuntimeError(before.content)

            print("\nOriginal model:")
            print(json.dumps(
                before.structuredContent,
                indent=2
            ))

            # Modify the length parameter.
            print("\nChanging length from 150 mm to 200 mm...")

            modification = await session.call_tool(
                "set_parameter",
                arguments={
                    "name": "d2",
                    "value": "200 mm"
                }
            )

            if modification.isError:
                raise RuntimeError(modification.content)

            print("\nModification result:")
            print(json.dumps(
                modification.structuredContent,
                indent=2
            ))

            # Inspect the modified model.
            after = await session.call_tool(
                "inspect_design",
                arguments={
                    "sketches": False
                }
            )

            if after.isError:
                raise RuntimeError(after.content)

            print("\nModified model:")
            print(json.dumps(
                after.structuredContent,
                indent=2
            ))


if __name__ == "__main__":
    asyncio.run(main())

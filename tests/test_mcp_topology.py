
"""Inspect cylindrical geometry through SolidCraft MCP."""

import asyncio
import json
from pathlib import Path

from src.mcp_client import connect_mcp, call_tool
from tests.fixture_utils import prepare_fixture


BASE_DIR = Path(__file__).resolve().parent.parent

# MODEL_PATH = (
#     BASE_DIR
#     / "outputs"
#     / "run_565e7b2b"
#     / "modified_plate_93f1ce5d.sc"
# )

MODEL_PATH = prepare_fixture("modified_plate.sc")

async def main():

    async with connect_mcp(MODEL_PATH) as session:

        print("MCP connection established.")

        # Discover the body_topology tool schema.
        tools = await session.list_tools()

        for tool in tools.tools:

            if tool.name == "body_topology":

                print("\nbody_topology schema:")

                print(json.dumps(
                    tool.inputSchema,
                    indent=2
                ))

                break

        # Inspect the cylindrical geometry.
        print("\nInspecting cylindrical geometry...")

        topology = await call_tool(
            session,
            "body_topology",
            {
                "body": "Body1",
                "faces": "cylinders"
            }
        )

        print("\nTopology result:")

        print(json.dumps(
            topology,
            indent=2,
            ensure_ascii=False
        ))

        # Save the topology report.
        report_path = (
            MODEL_PATH.parent / "topology_report.json"
        )

        with report_path.open(
            "w", encoding="utf-8"
        ) as file:

            json.dump(
                topology,
                file,
                indent=2,
                ensure_ascii=False
            )

        print("\nReport saved:", report_path)


if __name__ == "__main__":
    asyncio.run(main())

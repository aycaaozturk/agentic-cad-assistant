"""Test the connection to the SolidCraft MCP server."""
# and discover tools
import asyncio
import shutil
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parent.parent


async def main():

    # Find the installed SolidCraft executable.
    executable = shutil.which("solidcraft-cli")

    if executable is None:
        raise RuntimeError("SolidCraft CLI was not found.")

    # Configure the SolidCraft MCP server.
    server_params = StdioServerParameters(
        command=executable,
        args=[
            "mcp",
            "--headless",
            "--structured",
            "--all-tools",
            "--allow-path", str(BASE_DIR / "examples"),
            "--allow-path", str(BASE_DIR / "outputs"),
            "--require-allow-path"
        ]
    )

    print("Starting SolidCraft MCP server...", flush=True)

    # Establish communication with the MCP server.
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize the MCP connection.
            await session.initialize()

            print("\nMCP connection established.")

            # Discover available tools.
            response = await session.list_tools()

            print(f"\nAvailable tools: {len(response.tools)}")

            for tool in response.tools:
                print(f"- {tool.name}")

            # Display the schema of the inspection tool.
            for tool in response.tools:

                if tool.name == "inspect_design":

                    print("\ninspect_design schema:")

                    print(json.dumps(
                        tool.inputSchema,
                        indent=2
                    ))


if __name__ == "__main__":
    asyncio.run(main())
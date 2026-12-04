
"""Communicate with SolidCraft through MCP."""

import shutil
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
#communication between python and solidcraft through mcp
# basically MCP communication layer

@asynccontextmanager
async def connect_mcp(model_path: Path):     # output: establishes a mcp connection with solidcraft

      # intput: already existing cad model to modify/work on the model
    """Open a SolidCraft MCP session with an existing model."""

    executable = shutil.which("solidcraft-cli")  # finds app on the pc

    if executable is None:
        raise RuntimeError("SolidCraft CLI was not found.")

    model_path = model_path.resolve()

    if not model_path.is_file():
        raise FileNotFoundError(model_path)

    if not model_path.is_relative_to(OUTPUTS_DIR.resolve()):
        raise ValueError("Model must be inside the outputs directory.")

    # with which settings we start the MCP server

    server_params = StdioServerParameters(
        command=executable,
        args=[
            "mcp",          # starts solidcraft as mcp server
            "--headless",   #no gui
            "--structured", # returns machine readable outputs
            "--compact",    # results more compact
            "--all-tools",   # lists all available tools
            "--param-check", "strict",   # rejects commands without invalid params
            "--in", str(model_path),      # which cad model to open
            "--allow-path", str(OUTPUTS_DIR),  # file to work on
            "--require-allow-path"
        ]
    )

    # start communication channel

    async with stdio_client(server_params) as (read, write): 
         # when youre out of this block, no connection

        # read messages from solidcraft
        # write messages to solidcraft

        async with ClientSession(read, write) as session:

            await session.initialize()

            yield session

     # output: usable mcp session

async def call_tool(    # allows using solidcraft tools
        
        # output: result of the action of solidcraft

    session: ClientSession,   # open mcp session
    name: str,               # mcp tool
    arguments: dict         # parameters
) -> dict:
    """Execute an MCP tool and return its structured result."""

    response = await session.call_tool(
        name,
        arguments=arguments
    )

    if response.isError:
        raise RuntimeError(
            f"MCP tool {name} failed: {response.content}"
        )

    data = response.structuredContent

    if data is None or "result" not in data:
        raise RuntimeError(
            f"No structured result returned by {name}."
        )

    return data["result"]   # result from mcp tool



async def inspect_topology(model_path: Path) -> dict:
    """Return cylindrical geometry of an existing CAD model."""

    async with connect_mcp(model_path) as session:

        return await call_tool(
            session,
            "body_topology",
            {
                "body": "Body1",
                "faces": "cylinders"
            }
        )
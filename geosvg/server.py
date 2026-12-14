"""Expose the same constrained generator to a local GIS agent."""

import os
from pathlib import Path
from uuid import uuid4

from mcp.server.fastmcp import FastMCP

from .engine import generate, select

server = FastMCP("GeoSVG")


@server.tool()
def create_story(prompt: str, duration: int = 40, qwen4_low: bool = False) -> dict:
    """Create an offline map for Ohio, North Sea, Naperville, ERGIS or point coverage.
    Name one dataset. For local points ask about duplicate records or unique IDs.
    Set qwen4_low to true to use a saved 40-second Qwen4 plan.
    Use a duration of 32 to 48 seconds. Return a local file path and the verified shots.
    """
    case, _ = select(prompt)
    database = os.getenv("GEOSVG_POINTS") if case == "points" else None
    output = Path(os.getenv("GEOSVG_OUTPUT", "output")) / f"{case}-{uuid4().hex}.html"
    return generate(prompt, output, duration, case, database, qwen4_low=qwen4_low)


if __name__ == "__main__":
    server.run(transport="stdio")

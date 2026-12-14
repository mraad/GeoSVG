"""Expose the same constrained generator to a local GIS agent."""

import asyncio
import os
from pathlib import Path
from uuid import uuid4

from mcp.server.fastmcp import FastMCP

from .discovery import discover
from .engine import generate, select

server = FastMCP("GeoSVG")


@server.tool()
async def discover_stories() -> list[dict]:
    """List point tables and questions for the configured data source."""
    return await asyncio.to_thread(discover, os.getenv("GEOSVG_POINTS"))


@server.tool()
async def create_story(
    prompt: str,
    duration: int = 40,
    qwen4_low: bool = False,
    table: str | None = None,
    live: bool = False,
    high_reasoning: bool = False,
    narrate: bool = False,
    video: bool = False,
    prove: bool = False,
    prove_spatial: bool = False,
) -> dict:
    """Create an offline map for Ohio, North Sea, Naperville, ERGIS or point coverage.
    Name one dataset. For local points ask about duplicate records or unique IDs.
    Set prove_spatial to include relative positions and ID ranks for up to 64 valid local rows.
    Set prove for a point grid with a required Lean peak and share proof.
    Set live for Qwen4 low reasoning. Add high_reasoning for complex relationships.
    Inspect planner and errors for offline fallback.
    Set qwen4_low to true to use a saved 40-second Qwen4 plan.
    Use a duration of 32 to 48 seconds. Return a local file path and the verified shots.
    """
    case, _ = select(prompt, "points" if table else None)
    database = os.getenv("GEOSVG_POINTS") if case == "points" else None
    output = Path(os.getenv("GEOSVG_OUTPUT", "output")) / f"{case}-{uuid4().hex}.html"
    return await asyncio.to_thread(
        generate,
        prompt,
        output,
        duration,
        case,
        database,
        qwen4_low=qwen4_low,
        table=table,
        live=live,
        high_reasoning=high_reasoning,
        narrate=narrate,
        video=video,
        prove=prove,
        prove_spatial=prove_spatial,
    )


if __name__ == "__main__":
    server.run(transport="stdio")

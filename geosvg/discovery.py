"""Read point schemas locally or through a loopback GeoCowork MCP server."""

import asyncio
import json
import os
from pathlib import Path

import duckdb

COLUMNS = """select table_name as tbl, lower(column_name) as col
from information_schema.columns join information_schema.tables
using(table_catalog,table_schema,table_name)
where table_schema='main' and table_catalog=current_database() and table_type='BASE TABLE'
order by table_name,ordinal_position"""


async def cowork_query(sql):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    port = int(os.environ.get("GEOSVG_COWORK_PORT", "8787"))
    async with (
        streamable_http_client(f"http://127.0.0.1:{port}/mcp/") as (
            reader,
            writer,
            _,
        ),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        reply = await session.call_tool("run_query", {"sql": sql, "max_rows": 10000})
    if reply.isError:
        raise ValueError("GeoCowork rejected the read-only query.")
    data = reply.structuredContent or json.loads(reply.content[0].text)
    if data["truncated"]:
        raise ValueError("GeoCowork truncated the result. Use the local database.")
    return [tuple(row[c["name"]] for c in data["columns"]) for row in data["rows"]]


def query(database, sql):
    if database == "geocowork":
        return asyncio.run(cowork_query(sql))
    with local_connection(database) as db:
        return db.execute(sql).fetchall()


def local_connection(database):
    if not database or not Path(database).is_file():
        raise ValueError("Supply a local DuckDB file or select GeoCowork.")
    return duckdb.connect(
        str(Path(database).resolve()),
        read_only=True,
        config={"enable_external_access": False},
    )


def discover(database):
    tables = {}
    for table, col in query(database, COLUMNS):
        tables.setdefault(table, set()).add(col)
    matches = []
    for table, cols in tables.items():
        key = next(
            (
                c
                for c in ("recareaid", "site_id", "site_use_id", "objectid", "id")
                if c in cols
            ),
            None,
        )
        pair = next(
            (
                pair
                for pair in (("longitude", "latitude"), ("lon", "lat"), ("lng", "lat"))
                if set(pair) <= cols
            ),
            None,
        )
        if key and pair:
            matches.append(
                {
                    "questions": [
                        "How many records can we map?",
                        "How many unique IDs have positions?",
                        "How many duplicate rows share an ID?",
                    ]
                    if key not in ("objectid", "id")
                    else [
                        "How many records can we map?",
                        "How many grid cells contain points?",
                        "What is the peak count per cell?",
                    ],
                    "table": table,
                    "key": key,
                    "longitude": pair[0],
                    "latitude": pair[1],
                }
            )
    return matches


def choose(database, table):
    matches = discover(database)
    if table:
        matches = [m for m in matches if m["table"] == table]
    if len(matches) != 1:
        raise ValueError("Select one point table from discover with --table.")
    return matches[0]

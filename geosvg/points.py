"""Count one position per ID in a trusted DuckDB point table."""

from collections import Counter

from .discovery import choose, query


def grid_counts(points):
    west, south = (min(p[0] for p in points), min(p[1] for p in points))
    width, height = (
        max(p[0] for p in points) - west,
        max(p[1] for p in points) - south,
    )
    if width and height:
        cells = Counter(
            (
                min(3, int(4 * (x - west) / width)),
                min(3, int(4 * (y - south) / height)),
            )
            for x, y, _ in points
        )
        return cells
    return Counter()


def analyze(database, table=None, *, prove=False):
    match = choose(database, table)
    table, key = match["table"], match["key"]
    quoted = table.replace('"', '""')
    lon, lat = match["longitude"], match["latitude"]
    sql = f"""with points as (
            select "{key}" as id, try_cast("{lon}" as double) as x,
                   try_cast("{lat}" as double) as y from main."{quoted}"
        ), checked as (
            select *, id is not null and trim(cast(id as varchar)) <> ''
                and x between -180 and 180 and y between -90 and 90 as ok from points
        )
        select count(*) as n, count(*) filter(ok) as valid, min(x) filter(ok) as lon, min(y) filter(ok) as lat,
               count(distinct (x,y)) filter(ok) as positions
        from checked group by id order by id limit 100001"""
    rows = query(database, sql)
    if len(rows) > 100000 or any(r[4] > 1 for r in rows):
        raise ValueError(
            "The table exceeds 100,000 ID groups or an ID has conflicting positions."
        )
    total = sum(r[0] for r in rows)
    valid = sum(r[1] for r in rows)
    points = [[x, y, n] for _, n, x, y, _ in rows if n]
    if not points:
        raise ValueError("No ID has a valid position.")
    facts = {
        "source": f"{table} grouped by {key}",
        "layers": ["Input rows", "Position check", "Repeated IDs", "Unique IDs"],
        "claims": {
            "records": f"Input rows = {total:,}.",
            "valid": f"Excluded rows = {total - valid:,}. Valid rows = {valid:,}.",
            "repeat": f"Additional rows for valid IDs = {valid - len(points):,}.",
            "unique": f"IDs with a valid position = {len(points):,}.",
        },
    }
    counts = [total, valid, valid - len(points), len(points)]
    grid = {}
    if prove or (key in ("objectid", "id") and valid == len(points)):
        cells = grid_counts(points)
        if cells:
            peak = max(cells.values())
            grid = {
                "cells": [[*cell, n] for cell, n in cells.items()],
                "table": table,
            }
            counts = [total, valid, len(cells), peak]
            facts["layers"] = [
                "Input records",
                "Mapped records",
                "Occupied cells",
                "Peak count",
            ]
            facts["claims"] = {
                "records": f"The table contains {total:,} records.",
                "valid": f"We can map {valid:,} records.",
                "occupied": f"Points appear in {len(cells)} of 16 grid cells.",
                "peak": f"The largest cell count is {peak:,}.",
            }
    chords = [[36, 43, 51, 60], [39, 46, 54, 63], [42, 49, 57, 66], [45, 52, 60, 69]]
    data = {
        "points": points,
        "counts": counts,
        **grid,
        "shots": [{"headline": h, "chord": c} for h, c in zip(facts["layers"], chords)],
    }
    if prove:
        if not grid:
            raise ValueError("A grid proof requires a span on both axes.")
        from proof.check import prove as prove_peak

        evidence = prove_peak(data, sql)
        data["proof"] = evidence
        data["counts"][1] = len(points)
        data["shots"][1]["headline"] = "Mapped IDs"
        data["shots"][3]["headline"] = evidence["title"]
        facts["layers"][1] = "Mapped IDs"
        facts["claims"]["valid"] = f"We can map {len(points):,} distinct IDs."
        facts["claims"]["peak"] = evidence["claim"]
    return facts, data

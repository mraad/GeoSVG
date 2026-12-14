"""Count one position per ID in a trusted DuckDB point table."""

import hashlib
from collections import Counter
from pathlib import Path

from .discovery import choose, local_connection, query

SPATIAL_LIMIT = 64


def offsets(values):
    """Express an axis in exact integer units of the stored binary coordinates."""
    ratios = [v.as_integer_ratio() for v in values]
    scale = max(d for _, d in ratios)
    ticks = [n * (scale // d) for n, d in ratios]
    low = min(ticks)
    return [t - low for t in ticks], max(ticks) - low


def grid_counts(points):
    xs, width = offsets(x for x, _, _ in points)
    ys, height = offsets(y for _, y, _ in points)
    if not width or not height:
        return Counter()
    return Counter(
        (min(3, 4 * x // width), min(3, 4 * y // height)) for x, y in zip(xs, ys)
    )


def file_state(path):
    if Path(str(path) + ".wal").exists():
        raise ValueError("Checkpoint the database before making a spatial proof.")
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def checked_snapshot(path, sql, raw, before):
    with local_connection(path) as db:
        rows = db.execute(sql).fetchall()
        if sum(row[1] for row in rows) > SPATIAL_LIMIT:
            raise ValueError(
                f"Spatial proofs support at most {SPATIAL_LIMIT} valid rows. Use --prove for aggregate checks."
            )
        # Compare the ordered ID groups with a second scan that keeps duplicates.
        reference = f"""with raw as ({raw})
            select id is distinct from lag(id) over (order by id) as first_id, x, y
            from raw where length(trim(cast(id as varchar))) > 0
            and abs(x) <= 180 and abs(y) <= 90
            order by id, first_id desc limit {SPATIAL_LIMIT + 1}"""
        samples = []
        rank = 0
        for first, x, y in db.execute(reference).fetchall():
            rank += int(first)
            samples.append((rank, x, y))
        groups = (row for row in rows if row[1])
        expected = [
            (i, row[2], row[3])
            for i, row in enumerate(groups, 1)
            for _ in range(row[1])
        ]
        if samples != expected:
            raise ValueError(
                "Spatial evidence differs from the source rows. Check for conflicting positions."
            )
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        if before != file_state(path):
            raise ValueError("Database changed during spatial verification.")
    return rows, samples, digest, reference


def analyze(database, table=None, *, prove=False, spatial=False):
    if spatial and (not database or database == "geocowork"):
        raise ValueError("Use a local DuckDB file for a spatial proof.")
    prove = prove or spatial
    if spatial:
        database = Path(database).resolve(strict=True)
        before = file_state(database)
    match = choose(database, table)
    table, key = match["table"], match["key"]
    quoted = table.replace('"', '""')
    lon, lat = match["longitude"], match["latitude"]
    raw = f'''select "{key}" as id, try_cast("{lon}" as double) as x,
                   try_cast("{lat}" as double) as y from main."{quoted}"'''
    sql = f"""with points as (
            {raw}
        ), checked as (
            select *, id is not null and trim(cast(id as varchar)) <> ''
                and x between -180 and 180 and y between -90 and 90 as ok from points
        )
        select count(*) as n, count(*) filter(ok) as valid, min(x) filter(ok) as lon, min(y) filter(ok) as lat,
               count(distinct (x,y)) filter(ok) as positions
        from checked group by id order by id limit 100001"""
    samples = digest = None
    if spatial:
        rows, samples, digest, reference = checked_snapshot(database, sql, raw, before)
        sql += ";\n" + reference
    else:
        rows = query(database, sql)
    if len(rows) > 100000 or any(r[4] > 1 for r in rows):
        raise ValueError(
            "The table exceeds 100,000 ID groups or an ID has conflicting positions."
        )
    total = sum(r[0] for r in rows)
    valid = sum(r[1] for r in rows)
    points = [[r[2], r[3], r[1]] for r in rows if r[1]]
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

        evidence = prove_peak(data, sql, samples, digest)
        data["proof"] = evidence
        data["counts"][1] = len(points)
        data["shots"][1]["headline"] = "Mapped IDs"
        data["shots"][3]["headline"] = evidence["title"]
        facts["layers"][1] = "Mapped IDs"
        facts["claims"]["valid"] = f"We can map {len(points):,} distinct IDs."
        facts["claims"]["peak"] = evidence["claim"]
    return facts, data

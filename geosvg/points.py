"""Count one position per ID in a trusted DuckDB point table."""

from pathlib import Path

import duckdb


def analyze(database):
    if not database or not Path(database).is_file():
        raise ValueError("Supply a local DuckDB file for the point analysis.")
    with duckdb.connect(
        str(Path(database).resolve()),
        read_only=True,
        config={"enable_external_access": False},
    ) as db:
        tables = db.execute("""select table_name, list(lower(column_name))
            from information_schema.columns join information_schema.tables
            using(table_catalog,table_schema,table_name)
            where table_schema='main' and table_type='BASE TABLE'
            group by table_name""").fetchall()
        matches = [
            (table, key)
            for table, cols in tables
            for key in ("recareaid", "site_id")
            if {key, "longitude", "latitude"} <= set(cols)
        ]
        if len(matches) != 1:
            raise ValueError(
                "Expected one point table with site_id or recareaid, longitude and latitude."
            )
        table, key = matches[0]
        quoted = table.replace('"', '""')
        rows = db.execute(f"""with points as (
            select {key} as id, try_cast(longitude as double) as x,
                   try_cast(latitude as double) as y from main."{quoted}"
        ), checked as (
            select *, id is not null and trim(cast(id as varchar)) <> ''
                and x between -180 and 180 and y between -90 and 90 as ok from points
        )
        select id, count(*), count(*) filter(ok), min(x) filter(ok), min(y) filter(ok),
               count(distinct (x,y)) filter(ok)
        from checked group by id order by id limit 100001""").fetchall()
    if len(rows) > 100000 or any(r[5] > 1 for r in rows):
        raise ValueError(
            "The table exceeds 100,000 ID groups or an ID has conflicting positions."
        )
    total = sum(r[1] for r in rows)
    valid = sum(r[2] for r in rows)
    points = [[x, y, n] for _, _, n, x, y, _ in rows if n]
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
    chords = [[36, 43, 51, 60], [39, 46, 54, 63], [42, 49, 57, 66], [45, 52, 60, 69]]
    return facts, {
        "points": points,
        "counts": [total, valid, valid - len(points), len(points)],
        "shots": [{"headline": h, "chord": c} for h, c in zip(facts["layers"], chords)],
    }

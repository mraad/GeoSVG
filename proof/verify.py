"""Rebuild a spatial proof from a trusted DuckDB file without executing the supplied proof."""

import argparse
from pathlib import Path

import duckdb

from geosvg.points import analyze


def verify(database, table, proof):
    _, data = analyze(database, table, spatial=True)
    evidence = data["proof"]
    expected = evidence["lean"].encode()
    with proof.open("rb") as file:
        if file.read(len(expected) + 1) != expected:
            raise ValueError(
                "Proof mismatch. Check the database snapshot, table, proof and GeoSVG version."
            )
    return evidence["snapshot"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("table")
    parser.add_argument("proof", type=Path)
    try:
        digest = verify(**vars(parser.parse_args()))
    except (OSError, RuntimeError, ValueError, duckdb.Error) as error:
        parser.error(str(error))
    print("Matched spatial proof for DuckDB SHA-256", digest)

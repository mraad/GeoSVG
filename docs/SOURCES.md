# Source snapshot register

The [build guide](../BUILD.md) identifies the four original databases. The [point test](POINTS.md) and the [GeoCowork trial](LIVE.md) cover two additional databases. The repository does not document a redistribution grant for these six snapshots. “Unverified” means the evidence is missing here. It does not describe the owner's terms.

| Snapshot | Material to check | Evidence for this copy | Release status |
| --- | --- | --- | --- |
| Ohio.duckdb | Adams County crashes and street geometry, 2020–2024 | [Ohio inputs](../BUILD.md#input-files) | Unverified |
| NorthSea.ddb | Wells, discoveries, pipelines and relationships | [North Sea inputs](../BUILD.md#input-files) | Unverified |
| Naperville.duckdb | Pipe risk, survey 0012, logger areas and breaks | [Naperville inputs](../BUILD.md#input-files) | Unverified |
| ERGIS.ddb | Leases, wells and annual production records | [ERGIS inputs](../BUILD.md#input-files) | Unverified |
| USDA recreation database | Recreation_Area_Activities and site positions | [Point query](POINTS.md) | Unverified |
| GeoCowork inventory | Street assets and their coordinates | [Trial](LIVE.md#sixth-database-trial) | Unverified |

Check the [Natural Earth land polygons](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/) separately from the North Sea database. The coastline and the offshore records have different sources.

## Additional planning trials

The [reliability experiment](../benchmark/RELIABILITY.md) used ten tables from two additional databases. T01 and T02 contain fire observations. T03 through T10 contain service locations or related inventories. The experiment used each table for analysis only. The local manifest, coordinates, table names, count grids and free text remain outside the repository. The saved plans contain case codes, timings, fact IDs and music. Redistribution terms remain unverified for both additional sources.

## Record the evidence for each proposed release

1. Identify the source provider.
2. Record the dataset version or delivery date.
3. Match the local snapshot to that delivery.
4. Save the terms or written permission for that version.
5. Identify the permitted outputs, such as records, geometry, aggregates or images.
6. Record the required attribution.
7. Record any restrictions on location detail.
8. Check the proposed files against the permitted outputs.
9. Update the release status for that snapshot.

Check the data inside HTML players. An offline player can contain coordinates even when its source database stays local. Use the invented [grid example](LIVE.md#read-the-map) for demonstrations until the new location data have been checked.

# Query framework verification

The deterministic query framework and equipment adapter passed the unchanged Unicode search fixture, the original public listing fixture and five new regressions in the existing rootless Docker sandbox. The search component was authored by Codex. The historical model qualification results retain their original outcomes. [Original Unicode fixture receipt](../state/evidence/pilot/recovery/phase12-framework/verification-20261203T030527873251/original-search.log) · [Public listing receipt](../state/evidence/pilot/recovery/phase12-framework/verification-20261203T030527873251/public-listing.log) · [Query regression receipt](../state/evidence/pilot/recovery/phase12-framework/verification-20261203T030527873251/query-regressions.log)

## Framework and adapter boundaries

The generic `Select` contract declares a trusted SQL statement, bound parameter names and types, and exact result columns. SQLite receives the bindings separately. The helper checks the returned column names, preserves statement order, and closes the result cursor while leaving connection and transaction ownership with the caller. The generic literal substring helper applies Python `str.casefold()` to the query and selected text columns. [Generic query framework](../framework/query/__init__.py)

`Select(sql, columns, parameters=())` exposes `rows(db, **bindings)`. For a synthetic text value, `Select("SELECT :value AS label", ("label",), (("value", (str,)),)).rows(db, value="Straße")` returns `[{"label": "Straße"}]`. Passing those rows to `literal_substring(rows, "STRASSE", ("label",))` keeps the row. The example uses a caller-owned connection.

The equipment adapter supplies the approved columns and exact status values. Its fixed statement filters on `deleted_at IS NULL`, binds the optional status and orders by descending equipment ID. It searches name or description and treats percent and underscore literally. It accepts an empty search string as an unfiltered text search and reports invalid query types and status values through the existing `Invalid` class. The internal `search(db, query, status)` borrows the caller’s connection. The public-compatible `listing(path, q='', state=None)` closes the read connection it opens. The schema and interface contracts use their approved bytes. [Equipment adapter](../pilot_work/framework_integration/equipment_search.py) · [Approved implementation contract](../contracts/IMPLEMENTATION_CONTRACT.json)

| Verification area | Result |
| --- | --- |
| Unicode and field matching | `Straße` and `STRASSE` match, accented case equivalence works, and a hit in either name or description qualifies |
| Literal characters and ordering | Literal percent and underscore match, misses return an empty list, and results keep descending ID order |
| Status and deletion | Exact filters compose with search, soft-deleted records are excluded, and nondeleted decommissioned records are included |
| Input and result contracts | Empty search is accepted, invalid input is rejected, apostrophes survive binding, and missing, extra or wrongly typed bindings and mismatched result columns are rejected |
| Transaction ownership | Search sees uncommitted data on the caller’s connection and leaves the transaction open. The caller can roll back the changes |

## Pilot workload

The sandbox measured **2.478 ms nearest-rank p95** for 50 list calls and 50 Unicode search calls alternating against 1,000 synthetic records. Each sample included opening the read connection and returning the result. The host used an Intel Core i7-14700F. The sandbox was limited to two CPUs and 1 GiB RAM and ran Python 3.13.5 with SQLite 3.46.1. The approved browser request-to-render acceptance run remains pending full application integration. [All 100 query timings](../state/evidence/pilot/recovery/phase12-framework/verification-20261203T030527873251/query-timings.json) · [Approved verification plan](../state/artifacts/architecture/23ea1fd135b6448b8071c54b98c108b1/review-2/VERIFICATION_PLAN.md)

# Kyoto route source coverage · 2 December 2026

![Source positions and distinct positions near each approved route edge](coverage.svg)

| Actual check | Measured result | Boundary |
| --- | --- | --- |
| Global catalogue and spatial search | 14 collections; 167 image records | Dated 100-metre-expanded route rectangle |
| Collection-specific spatial searches | All 14 collections queried; union agrees with global search | Exact collection membership, coordinate bounds and terminal pagination checked |
| Five previously excluded broad albums | 14 records at three declared coordinates | Spatial slices examined; full worldwide albums remain outside this audit |
| Direct Taiwan origin search | 153 records at 153 declared coordinates | Every returned ID also appears in the global response |
| Direct MapComplete origin search | 14 records at three declared coordinates | Every returned ID also appears in the global response |
| Union across all queries | 167 distinct image IDs; 156 distinct coordinates | Zero IDs newly discovered relative to the earlier bounded and collection audits |
| Cameras within 50 metres of the route | 59 image records at 48 declared coordinates | Camera proximity only; ground/façade visibility unqualified |
| Nearby 360° sources | 11 positions, all projecting to route chainage 0 metres | Only edge 1 has 360° camera positions within 50 metres |
| Full route | All 54 original polylines measured; 1,353.444 metres | Continuous eastward surfaces and walking acceptance remain open |

The [frozen query plan](plan.json) predates acquisition. The
[inventory](inventory.json) identifies all 18 completed queries and their actual
terminal responses. Each source response retains an independent acquisition time,
URL, status, headers, byte count and SHA-256 receipt. Every terminal page contains
fewer than its 1,000-item limit. The [findings](findings.json) retain all records,
all 54 per-record edge distances, original rights, collection membership, direct
origin comparisons and independent counts for IDs and coordinates.

Queries use the documented STAC collection filter on `/api/search`. The official
OpenAPI snapshot and global index's reported origin-harvest metadata are retained
under `references/`. Direct-origin agreement addresses these observed source
instances and this dated rectangle. It does not establish global service or
capture completeness. No photographs were downloaded and no existing fitting or
evaluation assignment was changed.

The three broad-album positions provide multiple photographs at repeated declared
coordinates. Their metadata supplies no measured stereo baseline. GPS positions
and 50-metre proximity supply no visible-surface, ground, metric-scale or realism
acceptance. The result provides no new eastward reconstruction input for the
approved route. The existing captured surface and its acceptance limits remain
unchanged.

The [45-file manifest](manifest.json) records source, date, rights, location,
method, limitations, stored hashes and decoded hashes. [Offline verification and
reproduction](../../../tools/connector-route-sources/README.md) use committed
records and the original route. Raw responses, dependency packages, caches and
working runs remain in ignored artifacts.

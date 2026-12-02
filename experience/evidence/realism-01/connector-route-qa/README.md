# Independent route-source audit · 2 December 2026

The [retained report](report.json) independently checks the current
[source refresh](../connector-route-sources/README.md) against its exact HTTPS
responses and the original 54 route polylines.

| Recomputed observation | Result |
| --- | ---: |
| Spatial/catalog queries with verified terminal responses | 18 |
| Global image records / distinct declared positions | 167 / 156 |
| Collection-filter union / direct-origin union | Both equal all 167 global IDs |
| New IDs relative to both retained historical audits | 0 |
| Cross-query coordinate conflicts for the same ID | 0 |
| Original point-to-edge distances checked | 9,018 |
| Maximum difference from source audit distances | 0 m |
| Taiwan direct origin | 153 records / 153 positions |
| MapComplete direct origin | 14 records / 3 positions |

Edge 1 has 45 declared camera positions within 50 m, including 11 panorama
positions. Edges 18–23 have nearby MapComplete records; repeated coordinates
remain grouped. Edge 18 has one distinct position and edges 19–23 each have
three. Their metadata declares no 360° panoramas. Every other edge has zero
camera records within the same 50 m threshold in these responses.

The verifier checks actual URL parameters, bounding-box membership, collection
membership, complete saved pagination, unsaturated terminal responses, HTTP
body hashes, UUID and coordinate counts, all route distances and chainages,
per-edge counts and prior-audit membership. No response declares `numberMatched`;
terminal response observations retain the dated query scope. It uses an
independently authored producer with the same mature PyProj/Shapely geometry
libraries; it makes no new network requests.

Camera metadata and proximity establish neither visible façade/ground overlap
nor usable stereo baseline, source completeness, metric scale or route quality.
No ground or route gate passes from this audit. Source photographs were neither
downloaded nor visually inspected by this verifier.

The [manifest](manifest.json) binds three report/producer/dependency records;
the report binds each input file without copying raw source caches. This README
is outside that frozen manifest. [Reproduction](../../../tools/connector-route-qa/README.md)
uses committed source evidence and does not require ignored acquisition runs.

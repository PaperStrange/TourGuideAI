import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import ssl
from urllib.parse import urlencode, urljoin, urlparse

from pyproj import CRS, Transformer
import requests
from shapely.geometry import LineString, Point, box
from shapely.ops import transform, unary_union


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-route-sources"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-route-sources"
GEOGRAPHY = ROOT / "experience/src/neighborhoods/shijo-east/geography.json"
PREVIOUS = ROOT / "experience/evidence/realism-01/connector-source-intake"
BOUNDED = ROOT / "experience/evidence/realism-01/free-connector-next/records/findings.json"
HOSTS = {"api.panoramax.xyz", "panoramax.osm.tw", "panoramax.mapcomplete.org"}
BASE = "https://api.panoramax.xyz/api"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def load(path):
    return json.loads(path.read_bytes() if path.exists() else gzip.decompress(path.with_name(path.name + ".gz").read_bytes()))


def geometry():
    geo = load(GEOGRAPHY)
    frame = geo["frame"]
    edges = {edge["id"]: edge for edge in geo["navigation"]["edges"]}
    projection = CRS.from_proj4("+proj=aeqd +lat_0=35.0044 +lon_0=135.7655 +datum=WGS84 +units=m")
    forward = Transformer.from_crs(4326, projection, always_xy=True)
    inverse = Transformer.from_crs(projection, 4326, always_xy=True)
    geographic = [LineString([(frame["origin"]["longitude"] + p["x"] / frame["metresPerDegreeLon"],
        frame["origin"]["latitude"] + p["y"] / frame["metresPerDegreeLat"]) for p in edges[key]["points"]])
        for key in geo["selectedRoute"]["edgeIds"]]
    lines = [transform(forward.transform, line) for line in geographic]
    bounds = list(transform(inverse.transform, unary_union(lines).buffer(100)).bounds)
    return geo, forward, lines, bounds


def request(run, name, url):
    parsed = urlparse(url)
    assert parsed.scheme == "https" and parsed.netloc in HOSTS
    destination = run / name
    assert not destination.exists(), name
    response = requests.get(url, timeout=(15, 90), verify=ssl.get_default_verify_paths().cafile,
        headers={"User-Agent": "TourGuideAI-route-source-audit/1.0"})
    data = response.content
    assert len(data) <= 64 * 1024 * 1024
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    save(destination.with_name(destination.name + ".http.json"), {
        "url": url, "finalUrl": response.url, "collectedAt": datetime.now(timezone.utc).isoformat(),
        "status": response.status_code, "headers": dict(response.headers), "bytes": len(data), "sha256": sha(data)})
    response.raise_for_status()
    assert response.status_code == 200
    return response.json()


def paginate(run, name, url, field, collection=None, bounds=None):
    pages, rows, visited = [], [], set()
    while url:
        assert url not in visited and len(pages) < 100
        visited.add(url)
        filename = f"responses/{name}-{len(pages) + 1:03d}.json"
        payload = request(run, filename, url)
        features = payload[field]
        assert isinstance(features, list)
        following = [link["href"] for link in payload.get("links", []) if link["rel"] == "next"]
        assert len(following) <= 1
        if field == "features":
            for feature in features:
                assert feature["geometry"]["type"] == "Point"
                coordinates = feature["geometry"]["coordinates"]
                assert all(math.isfinite(value) for value in coordinates)
                assert box(*bounds).buffer(1e-10).covers(Point(*coordinates[:2])), feature["id"]
                if collection:
                    assert feature["collection"] == collection, feature["id"]
        if "numberReturned" in payload:
            assert payload["numberReturned"] == len(features)
        pages.append({"file": filename, "url": url, "count": len(features),
            "next": following[0] if following else None,
            "numberMatched": payload.get("numberMatched"), "numberReturned": payload.get("numberReturned")})
        rows.extend(features)
        url = urljoin(url, following[0]) if following else None
    assert len({row["id"] for row in rows}) == len(rows), name
    declared = {p["numberMatched"] for p in pages if p["numberMatched"] is not None}
    if declared:
        assert len(declared) == 1 and declared == {len(rows)}, name
    assert pages[-1]["count"] < 1000 or declared == {len(rows)}, "Saturated terminal response requires further enumeration"
    result = {"name": name, "field": field, "collection": collection, "bounds": bounds,
        "pages": pages, "records": len(rows), "terminalObserved": True,
        "uniqueIds": len({row["id"] for row in rows}), "scope": "Dated spatial query; global and origin completeness remain unverified"}
    print(json.dumps({"query": name, "records": len(rows), "pages": len(pages)}), flush=True)
    return result, rows


def acquire(run):
    assert run.is_relative_to(WORKSPACE) and not run.exists()
    run.mkdir(parents=True)
    geo, forward, lines, bounds = geometry()
    previous = load(PREVIOUS / "collection-selection.json")
    broad = sorted(row["id"] for row in previous["collections"] if not row["completeCollectionAudit"])
    origins = sorted({row["originalInstance"] for row in load(BOUNDED)["records"]})
    plan = {"declaredAt": datetime.now(timezone.utc).isoformat(), "bounds": bounds,
        "routeSha256": sha(GEOGRAPHY.read_bytes()), "routeEdges": len(lines), "routeMetres": geo["coverage"]["metres"],
        "previousBroadCollections": broad, "sourceOrigins": origins, "pageLimit": 1000,
        "coordinateToleranceDegrees": 1e-10,
        "method": "Refresh catalog/global spatial search; enumerate each dated catalog collection in the same bbox; compare both directly observed origin searches. Preserve exact source roles; no fitting or image acquisition.",
        "qualification": "Camera-position metadata only; no surface, ground, scale, overlap or route acceptance"}
    save(run / "plan.json", plan)
    request(run, "references/api-openapi.json", "https://api.panoramax.xyz/openapi.json")
    request(run, "references/instances.json", BASE + "/instances")
    query = {"bbox": ",".join(map(str, bounds)), "limit": 1000}
    inventory = {"completed": False, "queries": []}
    catalog, collections = paginate(run, "catalog", BASE + "/collections?" + urlencode(query), "collections")
    inventory["queries"].append(catalog)
    save(run / "inventory.json", inventory)
    queries = [("global", BASE + "/search?" + urlencode({**query, "sortby": "+id"}), None)]
    identifiers = sorted({row["id"] for row in collections} | set(broad))
    queries.extend(("collection-" + identifier,
        BASE + "/search?" + urlencode({**query, "collections": identifier, "sortby": "+id"}), identifier)
        for identifier in identifiers)
    queries.extend(("origin-" + urlparse(origin).netloc,
        origin.rstrip("/") + "/api/search?" + urlencode({**query, "sortby": "+id"}), None) for origin in origins)
    for name, url, collection in queries:
        result, _ = paginate(run, name, url, "features", collection, bounds)
        inventory["queries"].append(result)
        save(run / "inventory.json", inventory)
    inventory["completed"] = True
    save(run / "inventory.json", inventory)
    shutil.copyfile(__file__, run / "executed-audit.py")


def records(directory, query):
    result = []
    for page in query["pages"]:
        payload = load(directory / page["file"])
        rows = payload[query["field"]]
        assert len(rows) == page["count"]
        result.extend(rows)
    assert len(result) == query["records"] and len({row["id"] for row in result}) == len(result)
    return result


def calculate(directory):
    plan, inventory = load(directory / "plan.json"), load(directory / "inventory.json")
    assert inventory["completed"] and plan["routeSha256"] == sha(GEOGRAPHY.read_bytes())
    geo, forward, lines, bounds = geometry()
    assert plan["bounds"] == bounds
    queries = {query["name"]: records(directory, query) for query in inventory["queries"]}
    snapshots = {}
    comparisons = []
    global_ids = {row["id"] for row in queries["global"]}
    for name, features in queries.items():
        if name == "catalog":
            continue
        ids = {row["id"] for row in features}
        comparisons.append({"query": name, "records": len(features), "uniqueIds": len(ids),
            "uniqueCoordinates": len({tuple(row["geometry"]["coordinates"][:2]) for row in features}),
            "absentFromGlobalSearch": sorted(ids - global_ids), "globalIdsAbsentFromThisQuery": sorted(global_ids - ids)})
        for row in features:
            snapshots.setdefault(row["id"], []).append({"query": name, "feature": row})
    historical = load(BOUNDED)
    previous_local = load(PREVIOUS / "all-records.json")
    previous_ids = {row["id"] for row in historical["records"]} | {row["id"] for row in previous_local["records"]}
    rows = []
    cumulative = [0]
    for line in lines:
        cumulative.append(cumulative[-1] + line.length)
    for identifier, entries in sorted(snapshots.items()):
        primary = next((entry for entry in entries if entry["query"] == "global"), entries[0])["feature"]
        coordinates = primary["geometry"]["coordinates"]
        point = Point(*forward.transform(*coordinates[:2]))
        distances = [point.distance(line) for line in lines]
        nearest = distances.index(min(distances))
        properties = primary["properties"]
        rows.append({"id": identifier, "collection": primary["collection"], "coordinates": coordinates,
            "queries": [entry["query"] for entry in entries],
            "distinctReportedCoordinates": [list(values) for values in sorted({tuple(entry["feature"]["geometry"]["coordinates"]) for entry in entries})],
            "date": properties["datetime"], "license": properties.get("license"), "providers": primary.get("providers"),
            "horizontalAccuracyMetres": properties.get("quality:horizontal_accuracy"),
            "rank": properties.get("geovisio:rank_in_collection"), "fieldOfView": properties.get("pers:interior_orientation", {}).get("field_of_view"),
            "projection": properties.get("exif", {}).get("Xmp.GPano.ProjectionType"),
            "sourceSoftware": properties.get("exif", {}).get("Exif.Image.Software"),
            "source": next(link["href"] for link in primary["links"] if link["rel"] == "self"),
            "newToPriorAudits": identifier not in previous_ids, "nearestEdgeOrdinal": nearest + 1,
            "nearestEdgeId": geo["selectedRoute"]["edgeIds"][nearest], "routeDistanceMetres": distances[nearest],
            "nearestEdgeChainageMetres": lines[nearest].project(point),
            "routeChainageMetres": cumulative[nearest] + lines[nearest].project(point),
            "distanceToEachEdgeMetres": distances})
    edge_results = []
    for index, (identifier, line) in enumerate(zip(geo["selectedRoute"]["edgeIds"], lines)):
        eligible = [row for row in rows if row["distanceToEachEdgeMetres"][index] <= 50]
        panorama = [row for row in eligible if row["fieldOfView"] == 360]
        edge_results.append({"ordinal": index + 1, "id": identifier, "metres": line.length,
            "nearestDeclaredCameraMetres": min(row["distanceToEachEdgeMetres"][index] for row in rows),
            "camerasWithin25Metres": sum(row["distanceToEachEdgeMetres"][index] <= 25 for row in rows),
            "camerasWithin50Metres": len(eligible), "distinctPositionsWithin50Metres": len({tuple(row["coordinates"][:2]) for row in eligible}),
            "panoramasWithin50Metres": len(panorama),
            "distinctPanoramaPositionsWithin50Metres": len({tuple(row["coordinates"][:2]) for row in panorama}),
            "newCamerasWithin50Metres": sum(row["newToPriorAudits"] for row in eligible),
            "panoramaIdsWithin50Metres": [row["id"] for row in panorama], "surfaceQualified": False})
    broad = [item for item in comparisons if item["query"] in {"collection-" + identifier for identifier in plan["previousBroadCollections"]}]
    origin = [item for item in comparisons if item["query"].startswith("origin-")]
    new = [row for row in rows if row["newToPriorAudits"]]
    near = [row for row in rows if row["routeDistanceMetres"] <= 50]
    panorama_near = [row for row in near if row["fieldOfView"] == 360]
    return {"schemaVersion": 1, "planSha256": sha((directory / "plan.json").read_bytes()),
        "routeSha256": plan["routeSha256"], "routeEdges": len(lines), "routeMetres": geo["coverage"]["metres"],
        "globalRecords": len(global_ids), "unionRecords": len(rows), "newRecords": len(new),
        "newCamerasWithin50Metres": sum(row["routeDistanceMetres"] <= 50 for row in new),
        "uniqueCoordinates": len({tuple(row["coordinates"][:2]) for row in rows}),
        "camerasWithin50Metres": len(near),
        "uniqueCoordinatesWithin50Metres": len({tuple(row["coordinates"][:2]) for row in near}),
        "panoramasWithin50Metres": len(panorama_near),
        "panoramaRouteChainageRangeMetres": [min(row["routeChainageMetres"] for row in panorama_near), max(row["routeChainageMetres"] for row in panorama_near)] if panorama_near else [],
        "broadAlbumQueries": broad, "originQueries": origin, "queryComparisons": comparisons,
        "edges": edge_results, "records": rows, "routeQualified": False,
        "method": "Per-collection and origin STAC spatial searches; exact UUID deduplication, declared-coordinate comparisons and PyProj/Shapely distances to all54 original route polylines.",
        "limitations": "Terminal query scope and declared camera proximity only. Capture completeness, visible façade/ground overlap, metric scale, privacy edits, independent recognition and route acceptance remain unverified. Multiple images at one coordinate supply no measured stereo baseline."}


def audit(run):
    result = calculate(run)
    save(run / "findings.json", result)
    print(json.dumps({key: result[key] for key in ["globalRecords", "unionRecords", "newRecords", "newCamerasWithin50Metres"]}))


def plot(run):
    os.environ["MPLCONFIGDIR"] = str(WORKSPACE / "matplotlib")
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["svg.hashsalt"] = "TourGuideAI-route-source-audit"
    from matplotlib import pyplot

    result = load(run / "findings.json")
    geo, forward, lines, _ = geometry()
    fig, axes = pyplot.subplots(2, 1, figsize=(13, 8), gridspec_kw={"height_ratios": [2, 1]})
    unique = {tuple(row["coordinates"][:2]) for row in result["records"]}
    xy = [forward.transform(*point) for point in sorted(unique)]
    axes[0].scatter(*zip(*xy), s=18, color="#8b99aa", label=f"{len(unique)} declared positions; no surface qualification")
    for index, line in enumerate(lines):
        axes[0].plot(*line.xy, color="#275b49", linewidth=3, label="Approved 54-edge route" if index == 0 else None)
    for index, sight in enumerate(geo["sights"]):
        x, y = forward.transform(sight["longitude"], sight["latitude"])
        axes[0].scatter([x], [y], marker="D", s=38, color="#c87c35")
        axes[0].annotate(str(index + 1), (x, y), xytext=(5, 7), textcoords="offset points")
    axes[0].set_aspect("equal", adjustable="datalim")
    axes[0].set_title("Kyoto source positions · 2 December 2026 spatial audit")
    axes[0].set_xlabel("Local east coordinate / metres")
    axes[0].set_ylabel("Local north coordinate / metres")
    axes[0].legend(loc="lower right", fontsize=8)
    ordinals = [row["ordinal"] for row in result["edges"]]
    axes[1].bar(ordinals, [row["distinctPositionsWithin50Metres"] for row in result["edges"]], color="#b5bdc6", label="Distinct declared positions within 50 m")
    axes[1].bar(ordinals, [row["distinctPanoramaPositionsWithin50Metres"] for row in result["edges"]], color="#275b49", label="Distinct 360° positions within 50 m")
    axes[1].set_xlim(0.25, len(lines) + 0.75)
    axes[1].set_xlabel("Approved route edge ordinal")
    axes[1].set_ylabel("Declared positions")
    axes[1].legend(loc="upper right", fontsize=8)
    fig.text(0.02, 0.015, "Proximity is metadata only. Visible ground/façade coverage, stereo baseline, metric scale and route acceptance remain open.", fontsize=9)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(run / "coverage.svg", metadata={"Date": None})
    pyplot.close(fig)


def retain(run):
    assert not EVIDENCE.exists()
    result = calculate(run)
    assert result == load(run / "findings.json")
    EVIDENCE.mkdir(parents=True)
    source_records = []
    for path in sorted(run.rglob("*")):
        if not path.is_file() or path.suffix not in {".json", ".py", ".svg"}:
            continue
        relative = path.relative_to(run)
        destination = EVIDENCE / relative
        raw = path.read_bytes()
        compressed = relative.parts[0] in {"responses", "references"} and not path.name.endswith(".http.json")
        stored = gzip.compress(raw, mtime=0) if compressed else raw
        if compressed:
            destination = destination.with_name(destination.name + ".gz")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(stored)
        source_records.append({"path": str(destination.relative_to(EVIDENCE)), "bytes": len(stored), "sha256": sha(stored),
            "decodedBytes": len(raw), "decodedSha256": sha(raw), "compressed": destination.suffix == ".gz",
            "source": str(path.relative_to(ROOT)), "date": datetime.now(timezone.utc).isoformat(),
            "rights": "Provider metadata; per-image rights and attribution remain in source records. No new photographs retained.",
            "location": "Approved Kyoto54-edge route bounding rectangle plus100metres",
            "method": "Exact HTTPS responses, acquisition receipts and deterministic spatial metadata measurements",
            "limitations": "Camera metadata supplies no surface, ground or route acceptance; source completeness remains bounded."})
    save(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": source_records,
        "producer": {"path": str(Path(__file__).relative_to(ROOT)), "sha256": sha(Path(__file__).read_bytes())},
        "bindings": [{"path": str(path.relative_to(ROOT)), "sha256": sha(path.read_bytes())} for path in [GEOGRAPHY, BOUNDED,
            PREVIOUS / "all-records.json.gz", PREVIOUS / "collection-selection.json", Path(__file__).with_name("requirements.txt")]]})
    verify()


def verify():
    manifest = load(EVIDENCE / "manifest.json")
    listed = {record["path"] for record in manifest["files"]}
    actual = {str(path.relative_to(EVIDENCE)) for path in EVIDENCE.rglob("*")
        if path.is_file() and path.name not in {"manifest.json", "README.md"}}
    assert actual == listed and len(listed) == len(manifest["files"])
    assert sha((ROOT / manifest["producer"]["path"]).read_bytes()) == manifest["producer"]["sha256"]
    for binding in manifest["bindings"]:
        assert sha((ROOT / binding["path"]).read_bytes()) == binding["sha256"]
    for record in manifest["files"]:
        data = (EVIDENCE / record["path"]).read_bytes()
        assert len(data) == record["bytes"] and sha(data) == record["sha256"]
        decoded = gzip.decompress(data) if record["compressed"] else data
        assert len(decoded) == record["decodedBytes"] and sha(decoded) == record["decodedSha256"]
    inventory = load(EVIDENCE / "inventory.json")
    plan = load(EVIDENCE / "plan.json")
    for query in inventory["queries"]:
        seen = set()
        matched_counts = set()
        for page in query["pages"]:
            payload = load(EVIDENCE / page["file"])
            receipt = load(EVIDENCE / (page["file"] + ".http.json"))
            raw = gzip.decompress((EVIDENCE / (page["file"] + ".gz")).read_bytes())
            assert receipt["url"] == page["url"] and receipt["status"] == 200
            assert receipt["bytes"] == len(raw) and receipt["sha256"] == sha(raw)
            assert page["url"] not in seen
            seen.add(page["url"])
            rows = payload[query["field"]]
            assert len(rows) == page["count"]
            if payload.get("numberMatched") is not None:
                matched_counts.add(payload["numberMatched"])
            if payload.get("numberReturned") is not None:
                assert payload["numberReturned"] == len(rows)
            following = [link["href"] for link in payload.get("links", []) if link["rel"] == "next"]
            assert following == ([page["next"]] if page["next"] else [])
            for row in rows if query["field"] == "features" else []:
                assert box(*plan["bounds"]).buffer(plan["coordinateToleranceDegrees"]).covers(Point(*row["geometry"]["coordinates"][:2]))
                if query["collection"]:
                    assert row["collection"] == query["collection"]
        assert query["pages"][-1]["next"] is None
        assert query["pages"][-1]["count"] < plan["pageLimit"] or matched_counts == {query["records"]}
        if matched_counts:
            assert matched_counts == {query["records"]}
    result = calculate(EVIDENCE)
    assert result == load(EVIDENCE / "findings.json")
    print(json.dumps({"verifiedFiles": len(manifest["files"]), "queries": len(inventory["queries"]),
        "routeEdges": result["routeEdges"], "unionRecords": result["unionRecords"], "newRecords": result["newRecords"], "routeQualified": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["acquire", "audit", "plot", "retain", "verify"])
    parser.add_argument("--run", type=Path)
    arguments = parser.parse_args()
    if arguments.stage == "verify":
        verify()
    else:
        assert arguments.run is not None
        assert arguments.run.resolve().is_relative_to(WORKSPACE)
        globals()[arguments.stage](arguments.run.resolve())

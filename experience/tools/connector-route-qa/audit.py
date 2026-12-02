import argparse
from collections import defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import shutil
from urllib.parse import parse_qs, urljoin, urlsplit

import pyproj
from pyproj import Transformer
import shapely
from shapely.geometry import LineString, Point


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "experience/evidence/realism-01/connector-route-sources"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-route-qa"
WORKSPACE = ROOT / "artifacts/realism-01/connector-route-qa"
GEOGRAPHY = ROOT / "experience/src/neighborhoods/shijo-east/geography.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def measure():
    identities = {}

    def read(path):
        if not path.exists():
            path = path.with_name(path.name + ".gz")
        encoded = path.read_bytes()
        identities[str(path.relative_to(ROOT))] = {"bytes": len(encoded), "sha256": digest(encoded)}
        return json.loads(gzip.decompress(encoded) if path.suffix == ".gz" else encoded)

    plan = read(SOURCE / "plan.json")
    inventory = read(SOURCE / "inventory.json")
    result = read(SOURCE / "findings.json")
    route = read(GEOGRAPHY)
    assert inventory["completed"] and result["routeQualified"] is False
    assert plan["routeSha256"] == identities[str(GEOGRAPHY.relative_to(ROOT))]["sha256"]
    bounds, tolerance = plan["bounds"], plan["coordinateToleranceDegrees"]
    assert len(bounds) == 4 and bounds[0] < bounds[2] and bounds[1] < bounds[3]
    by_query, query_reports, memberships = {}, [], defaultdict(list)
    for query in inventory["queries"]:
        name = query["name"]
        assert name not in by_query
        rows, visited, matched = [], set(), set()
        for index, page in enumerate(query["pages"]):
            assert page["url"] not in visited
            visited.add(page["url"])
            payload = read(SOURCE / page["file"])
            receipt = read(SOURCE / (page["file"] + ".http.json"))
            encoded = (SOURCE / (page["file"] + ".gz")).read_bytes()
            body = gzip.decompress(encoded)
            assert receipt["status"] == 200 and receipt["url"] == page["url"]
            assert receipt["bytes"] == len(body) and receipt["sha256"] == digest(body)
            parameters = parse_qs(urlsplit(page["url"]).query)
            assert int(parameters["limit"][0]) == plan["pageLimit"]
            assert [float(value) for value in parameters["bbox"][0].split(",")] == bounds
            if query["collection"]:
                assert parameters["collections"] == [query["collection"]]
            values = payload[query["field"]]
            assert len(values) == page["count"]
            assert payload.get("numberReturned", len(values)) == len(values)
            if payload.get("numberMatched") is not None:
                matched.add(payload["numberMatched"])
            following = [link["href"] for link in payload.get("links", []) if link["rel"] == "next"]
            assert following == ([page["next"]] if page["next"] else [])
            if following:
                assert index + 1 < len(query["pages"])
                assert urljoin(page["url"], following[0]) == query["pages"][index + 1]["url"]
            else:
                assert index + 1 == len(query["pages"])
            for item in values if query["field"] == "features" else []:
                assert item["geometry"]["type"] == "Point"
                coordinates = item["geometry"]["coordinates"]
                assert all(math.isfinite(value) for value in coordinates)
                longitude, latitude = coordinates[:2]
                assert bounds[0] - tolerance <= longitude <= bounds[2] + tolerance
                assert bounds[1] - tolerance <= latitude <= bounds[3] + tolerance
                assert query["collection"] is None or item["collection"] == query["collection"]
                memberships[item["id"]].append((name, item))
            rows.extend(values)
        assert query["terminalObserved"] and query["pages"][-1]["next"] is None
        assert len({item["id"] for item in rows}) == len(rows) == query["records"] == query["uniqueIds"]
        assert not matched or matched == {len(rows)}
        assert query["pages"][-1]["count"] < plan["pageLimit"] or matched == {len(rows)}
        by_query[name] = {item["id"]: item for item in rows}
        query_reports.append({"name": name, "records": len(rows), "pages": len(query["pages"]),
            "uniquePositions": len({tuple(item["geometry"]["coordinates"][:2]) for item in rows}) if query["field"] == "features" else None,
            "terminalObserved": True, "reportedMatchedCount": next(iter(matched)) if matched else None})

    catalog = set(by_query["catalog"])
    filtered = {name.removeprefix("collection-") for name in by_query if name.startswith("collection-")}
    assert filtered == catalog | set(plan["previousBroadCollections"])
    global_ids = set(by_query["global"])
    collection_union = set().union(*(set(rows) for name, rows in by_query.items() if name.startswith("collection-")))
    origin_union = set().union(*(set(rows) for name, rows in by_query.items() if name.startswith("origin-")))
    assert global_ids == collection_union == origin_union == set(memberships)
    for identifier in catalog:
        expected = {key for key, item in by_query["global"].items() if item["collection"] == identifier}
        assert set(by_query["collection-" + identifier]) == expected
    coordinate_conflicts = {key: sorted({tuple(item["geometry"]["coordinates"]) for _, item in entries})
        for key, entries in memberships.items() if len({tuple(item["geometry"]["coordinates"]) for _, item in entries}) > 1}

    prior_local = read(ROOT / "experience/evidence/realism-01/connector-source-intake/all-records.json.gz")
    prior_bounded = read(ROOT / "experience/evidence/realism-01/free-connector-next/records/findings.json")
    prior_ids = {item["id"] for item in prior_local["records"]} | {item["id"] for item in prior_bounded["records"]}
    new_ids = global_ids - prior_ids
    assert result["globalRecords"] == result["unionRecords"] == len(global_ids)
    assert result["newRecords"] == len(new_ids)

    # 独立构造原始路线，并逐项比较所有点到全部路线段的距离。
    project = Transformer.from_crs("EPSG:4326", "+proj=aeqd +lat_0=35.0044 +lon_0=135.7655 +datum=WGS84 +units=m", always_xy=True)
    frame = route["frame"]
    edge_definitions = {item["id"]: item for item in route["navigation"]["edges"]}
    edge_ids = route["selectedRoute"]["edgeIds"]
    lines = []
    for edge_id in edge_ids:
        points = edge_definitions[edge_id]["points"]
        lines.append(LineString([project.transform(frame["origin"]["longitude"] + point["x"] / frame["metresPerDegreeLon"],
            frame["origin"]["latitude"] + point["y"] / frame["metresPerDegreeLat"]) for point in points]))
    assert len(lines) == result["routeEdges"] == 54
    claimed = {item["id"]: item for item in result["records"]}
    assert set(claimed) == global_ids
    observations, maximum_error = {}, 0.0
    for identifier in sorted(global_ids):
        item = by_query["global"][identifier]
        record = claimed[identifier]
        coordinates = item["geometry"]["coordinates"]
        point = Point(*project.transform(*coordinates[:2]))
        distances = [point.distance(line) for line in lines]
        assert len(record["distanceToEachEdgeMetres"]) == len(distances)
        errors = [abs(left - right) for left, right in zip(distances, record["distanceToEachEdgeMetres"])]
        maximum_error = max(maximum_error, *errors)
        assert max(errors) < 1e-8
        nearest = min(range(len(lines)), key=distances.__getitem__)
        chainage = lines[nearest].project(point)
        assert record["coordinates"] == coordinates and record["collection"] == item["collection"]
        assert record["nearestEdgeOrdinal"] == nearest + 1 and record["nearestEdgeId"] == edge_ids[nearest]
        assert abs(record["routeDistanceMetres"] - distances[nearest]) < 1e-8
        assert abs(record["nearestEdgeChainageMetres"] - chainage) < 1e-8
        assert abs(record["routeChainageMetres"] - (sum(line.length for line in lines[:nearest]) + chainage)) < 1e-8
        assert record["newToPriorAudits"] == (identifier in new_ids)
        assert record["queries"] == [name for name, _ in memberships[identifier]]
        assert record["distinctReportedCoordinates"] == [list(value) for value in sorted({tuple(member["geometry"]["coordinates"]) for _, member in memberships[identifier]})]
        field_of_view = item["properties"].get("pers:interior_orientation", {}).get("field_of_view")
        assert record["fieldOfView"] == field_of_view
        observations[identifier] = {"distances": distances, "coordinates": tuple(coordinates[:2]), "panorama": field_of_view == 360}
    edge_reports = []
    for index, record in enumerate(result["edges"]):
        ids = [identifier for identifier, row in observations.items() if row["distances"][index] <= 50]
        panoramic = [identifier for identifier in ids if observations[identifier]["panorama"]]
        counts = {"camerasWithin25Metres": sum(row["distances"][index] <= 25 for row in observations.values()),
            "camerasWithin50Metres": len(ids), "distinctPositionsWithin50Metres": len({observations[key]["coordinates"] for key in ids}),
            "panoramasWithin50Metres": len(panoramic), "distinctPanoramaPositionsWithin50Metres": len({observations[key]["coordinates"] for key in panoramic}),
            "newCamerasWithin50Metres": len(set(ids) & new_ids)}
        assert record["ordinal"] == index + 1 and record["id"] == edge_ids[index]
        assert abs(record["metres"] - lines[index].length) < 1e-8
        assert abs(record["nearestDeclaredCameraMetres"] - min(row["distances"][index] for row in observations.values())) < 1e-8
        assert record["surfaceQualified"] is False
        assert all(record[key] == value for key, value in counts.items())
        assert record["panoramaIdsWithin50Metres"] == panoramic
        edge_reports.append({"ordinal": index + 1, "id": edge_ids[index], **counts})
    assert result["newCamerasWithin50Metres"] == sum(min(observations[key]["distances"]) <= 50 for key in new_ids)
    for name, identity in identities.items():
        assert digest((ROOT / name).read_bytes()) == identity["sha256"]
    return {"queries": query_reports, "globalRecords": len(global_ids), "newRecords": len(new_ids),
        "collectionUnionMatchesGlobal": True, "originUnionMatchesGlobal": True,
        "coordinateConflicts": coordinate_conflicts, "pointEdgeDistances": len(observations) * len(lines),
        "maximumDistanceDifferenceMetres": maximum_error, "edges": edge_reports,
        "dependencies": identities, "routeQualified": False,
        "limitations": "Independent retained-response and numeric metadata verification; same source responses and mature projection/geometry libraries. No new service request, imagery review, surface reconstruction, ground, scale, capture completeness or route acceptance."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--retain", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    measurement = measure()
    if args.verify:
        manifest = json.loads((EVIDENCE / "manifest.json").read_bytes())
        for item in manifest["files"]:
            encoded = (EVIDENCE / item["path"]).read_bytes()
            assert len(encoded) == item["bytes"] and digest(encoded) == item["sha256"]
        report = json.loads((EVIDENCE / "report.json").read_bytes())
        assert report["measurements"] == measurement
        assert report["producerSha256"] == digest(Path(__file__).read_bytes())
        print(json.dumps({"verifiedFiles": len(manifest["files"]), "queries": len(measurement["queries"]),
            "pointEdgeDistances": measurement["pointEdgeDistances"], "routeQualified": False}))
        return
    assert args.output is not None
    output = args.output.resolve()
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    output.mkdir(parents=True)
    report = {"date": datetime.now(timezone.utc).isoformat(), "measurements": measurement,
        "producerSha256": digest(Path(__file__).read_bytes()), "libraries": {"pyproj": pyproj.__version__, "shapely": shapely.__version__}}
    write(output / "report.json", report)
    shutil.copyfile(__file__, output / "executed-audit.py")
    if args.retain:
        assert not EVIDENCE.exists()
        EVIDENCE.mkdir(parents=True)
        files = []
        for source in [output / "report.json", output / "executed-audit.py", Path(__file__).with_name("requirements.txt")]:
            shutil.copyfile(source, EVIDENCE / source.name)
            encoded = source.read_bytes()
            files.append({"path": source.name, "bytes": len(encoded), "sha256": digest(encoded),
                "source": str(source.relative_to(ROOT)), "date": report["date"],
                "rights": "Repository-authored analysis; source metadata retains provider and per-image rights in referenced records",
                "location": "Approved Kyoto54-edge route and its100metre-expanded bounding rectangle",
                "method": "Independent pagination/filter/identity checks and all-point/all-edge calculations from retained service responses",
                "limitations": measurement["limitations"]})
        write(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": files, "routeQualified": False})
    print(json.dumps({"output": str(output.relative_to(ROOT)), "queries": len(measurement["queries"]),
        "records": measurement["globalRecords"], "pointEdgeDistances": measurement["pointEdgeDistances"], "routeQualified": False}))


if __name__ == "__main__":
    main()

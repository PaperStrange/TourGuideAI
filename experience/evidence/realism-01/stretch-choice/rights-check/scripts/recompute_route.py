import json
import math
import sys
from pathlib import Path

# 独立复算：只读路线文件，不读设计者的脚本或其输出
REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
GEOGRAPHY = REPO / "experience/src/neighborhoods/shijo-east/geography.json"
ROUTE_EDGES = REPO / "experience/evidence/realism-01/decision-materials/round3/route-edges.json"
PICTURE_DATA = REPO / "artifacts/realism-01/next-iteration/step2/stretch-choice.json"

STRETCHES = {"A": (1, 8), "B": (25, 54)}
PACES = {"stroll_1.0": 1.0, "benchmark_1.4": 1.4}

# WGS84 椭球
WGS84_A = 6378137.0
WGS84_F = 1 / 298.257223563


def vincenty(lat1, lon1, lat2, lon2):
    # Vincenty 反算公式，返回椭球面上的距离（米）
    if lat1 == lat2 and lon1 == lon2:
        return 0.0
    b = WGS84_A * (1 - WGS84_F)
    u1 = math.atan((1 - WGS84_F) * math.tan(math.radians(lat1)))
    u2 = math.atan((1 - WGS84_F) * math.tan(math.radians(lat2)))
    length = math.radians(lon2 - lon1)
    lam = length
    sin_u1, cos_u1, sin_u2, cos_u2 = math.sin(u1), math.cos(u1), math.sin(u2), math.cos(u2)
    for _ in range(200):
        sin_lam, cos_lam = math.sin(lam), math.cos(lam)
        sin_sigma = math.hypot(cos_u2 * sin_lam, cos_u1 * sin_u2 - sin_u1 * cos_u2 * cos_lam)
        cos_sigma = sin_u1 * sin_u2 + cos_u1 * cos_u2 * cos_lam
        sigma = math.atan2(sin_sigma, cos_sigma)
        sin_alpha = cos_u1 * cos_u2 * sin_lam / sin_sigma
        cos2_alpha = 1 - sin_alpha ** 2
        cos_2sigma_m = cos_sigma - 2 * sin_u1 * sin_u2 / cos2_alpha if cos2_alpha else 0.0
        c = WGS84_F / 16 * cos2_alpha * (4 + WGS84_F * (4 - 3 * cos2_alpha))
        previous = lam
        lam = length + (1 - c) * WGS84_F * sin_alpha * (
            sigma + c * sin_sigma * (cos_2sigma_m + c * cos_sigma * (-1 + 2 * cos_2sigma_m ** 2)))
        if abs(lam - previous) < 1e-12:
            break
    u_sq = cos2_alpha * (WGS84_A ** 2 - b ** 2) / b ** 2
    big_a = 1 + u_sq / 16384 * (4096 + u_sq * (-768 + u_sq * (320 - 175 * u_sq)))
    big_b = u_sq / 1024 * (256 + u_sq * (-128 + u_sq * (74 - 47 * u_sq)))
    delta = big_b * sin_sigma * (cos_2sigma_m + big_b / 4 * (
        cos_sigma * (-1 + 2 * cos_2sigma_m ** 2)
        - big_b / 6 * cos_2sigma_m * (-3 + 4 * sin_sigma ** 2) * (-3 + 4 * cos_2sigma_m ** 2)))
    return b * big_a * (sigma - delta)


def clock(seconds):
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} min {rest} s"


def main():
    geography = json.loads(GEOGRAPHY.read_text(encoding="utf-8"))
    listed = json.loads(ROUTE_EDGES.read_text(encoding="utf-8"))
    picture = json.loads(PICTURE_DATA.read_text(encoding="utf-8"))

    nodes = {node["id"]: node for node in geography["navigation"]["nodes"]}
    edges = {edge["id"]: edge for edge in geography["navigation"]["edges"]}
    route = geography["selectedRoute"]
    node_ids, edge_ids = route["nodeIds"], route["edgeIds"]

    rows = []
    for position, edge_id in enumerate(edge_ids, start=1):
        edge = edges[edge_id]
        start, end = node_ids[position - 1], node_ids[position]
        # 路线上相邻两个节点必须就是这条边的两端
        joined = {edge["from"], edge["to"]} == {start, end}
        points = edge["points"]
        planar = sum(math.hypot(q["x"] - p["x"], q["y"] - p["y"]) for p, q in zip(points, points[1:]))
        geodesic = vincenty(nodes[start]["latitude"], nodes[start]["longitude"],
                            nodes[end]["latitude"], nodes[end]["longitude"])
        rows.append({
            "edge": position,
            "joined": joined,
            "points": len(points),
            "stored": edge.get("lengthMetres"),
            "planar": planar,
            "geodesic_between_end_nodes": geodesic,
            "listed": listed["edges"][position - 1]["length_m"],
            "street": listed["edges"][position - 1].get("street"),
        })

    def total(first, last, key):
        return sum(row[key] for row in rows[first - 1:last])

    result = {
        "inputs": {
            "geography": str(GEOGRAPHY.relative_to(REPO)),
            "route_edges": str(ROUTE_EDGES.relative_to(REPO)),
            "route_id": route["id"],
            "edges_on_route": len(edge_ids),
            "nodes_on_route": len(node_ids),
            "every_edge_joins_its_two_route_nodes": all(row["joined"] for row in rows),
            "edges_with_a_stored_length": sum(1 for row in rows if row["stored"] is not None),
            "edges_with_more_than_two_points": sum(1 for row in rows if row["points"] > 2),
            "listed_edges": len(listed["edges"]),
        },
        "route": {
            "stored_field_selectedRoute_lengthMetres": route["lengthMetres"],
            "stored_field_geodesicLengthMetres": route.get("geodesicLengthMetres"),
            "recomputed_planar_m": total(1, len(rows), "planar"),
            "recomputed_geodesic_m": total(1, len(rows), "geodesic_between_end_nodes"),
            "listed_sum_m": total(1, len(rows), "listed"),
            "largest_planar_minus_listed_m": max(abs(row["planar"] - row["listed"]) for row in rows),
            "largest_planar_minus_geodesic_m": max(abs(row["planar"] - row["geodesic_between_end_nodes"]) for row in rows),
        },
        "stretches": {},
        "sights": [],
        "compare_with_picture": [],
    }
    if result["inputs"]["edges_with_a_stored_length"]:
        result["route"]["stored_edge_lengths_sum_m"] = sum(row["stored"] for row in rows if row["stored"] is not None)

    numbers = picture["numbers"]
    for letter, (first, last) in STRETCHES.items():
        planar = total(first, last, "planar")
        geodesic = total(first, last, "geodesic_between_end_nodes")
        listed_sum = total(first, last, "listed")
        start = total(1, first - 1, "planar") if first > 1 else 0.0
        entry = {
            "edges": [first, last],
            "start_m": start,
            "end_m": start + planar,
            "length_planar_m": planar,
            "length_geodesic_m": geodesic,
            "length_listed_m": listed_sum,
            "first_street": rows[first - 1]["street"],
            "last_street": rows[last - 1]["street"],
            "street_before": rows[first - 2]["street"] if first > 1 else None,
            "street_after": rows[last]["street"] if last < len(rows) else None,
            "times": {name: {"seconds": planar / pace, "clock": clock(planar / pace), "minutes": planar / pace / 60}
                      for name, pace in PACES.items()},
        }
        result["stretches"][letter] = entry
        shown_length = numbers[f"{letter}.length_m"]
        shown_time = numbers[f"{letter}.time"]
        shown_alt = numbers[f"{letter}.alt_time"]
        result["compare_with_picture"] += [
            {"what": f"{letter} length", "picture_value": shown_length["value"], "picture_shows": shown_length["shown"],
             "recomputed": round(planar, 3), "recomputed_geodesic": round(geodesic, 3),
             "agree": abs(shown_length["value"] - planar) <= 0.01 and shown_length["shown"] == f"{round(planar):,}"},
            {"what": f"{letter} time at 1.0 m/s", "picture_value": shown_time["value"], "picture_shows": shown_time["shown"],
             "recomputed": round(planar / 1.0, 1), "recomputed_clock": clock(planar / 1.0),
             "agree": shown_time["shown"] == clock(planar / 1.0)},
            {"what": f"{letter} time at 1.4 m/s", "picture_value": shown_alt["value"], "picture_shows": shown_alt["shown"],
             "recomputed": round(planar / 1.4, 1), "recomputed_clock": clock(planar / 1.4),
             "agree": shown_alt["shown"] == clock(planar / 1.4)},
            {"what": f"{letter} minutes field in stretches", "picture_value": picture["stretches"][letter]["minutes"],
             "recomputed": round(planar / 1.0 / 60, 2),
             "agree": abs(picture["stretches"][letter]["minutes"] - planar / 60) <= 0.005},
            {"what": f"{letter} start", "picture_value": numbers[f"{letter}.start_m"]["value"], "recomputed": round(start, 2),
             "agree": abs(numbers[f"{letter}.start_m"]["value"] - start) <= 0.01},
            {"what": f"{letter} end", "picture_value": numbers[f"{letter}.end_m"]["value"], "recomputed": round(start + planar, 2),
             "agree": abs(numbers[f"{letter}.end_m"]["value"] - (start + planar)) <= 0.01},
        ]

    between = total(9, 24, "planar")
    result["between_m"] = between
    result["compare_with_picture"].append(
        {"what": "part in neither stretch (edges 9 to 24)", "picture_value": numbers["between.length_m"]["value"],
         "recomputed": round(between, 2), "agree": abs(numbers["between.length_m"]["value"] - between) <= 0.01})
    result["compare_with_picture"].append(
        {"what": "route length", "picture_value": numbers["route.length_m"]["value"],
         "recomputed": round(total(1, len(rows), "planar"), 2),
         "agree": abs(numbers["route.length_m"]["value"] - total(1, len(rows), "planar")) <= 0.01})

    for index, sight in enumerate(geography["sights"], start=1):
        at = node_ids.index(sight["nodeId"]) if sight["nodeId"] in node_ids else None
        position = total(1, at, "planar") if at else (0.0 if at == 0 else None)
        shown = numbers[f"sight{index}.pos_m"]
        result["sights"].append({"n": index, "id": sight["id"], "route_node_index": at,
                                 "position_m": None if position is None else round(position, 2),
                                 "picture_value": shown["value"],
                                 "agree": position is not None and abs(shown["value"] - position) <= 0.01})

    result["edge_rows"] = [{key: (round(value, 3) if isinstance(value, float) else value) for key, value in row.items()}
                           for row in rows]
    result["all_agree"] = (all(row["agree"] for row in result["compare_with_picture"])
                           and all(row["agree"] for row in result["sights"]))
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    slim = {key: value for key, value in result.items() if key != "edge_rows"}
    print(json.dumps(slim, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

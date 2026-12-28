import argparse
import json
import re
import statistics
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT_FILE = HERE / "stretch-choice.json"
EXTRACT_FILE = HERE / "commons-files-by-stretch.json"

# 所有来源文件，路径相对仓库根目录
SOURCES = {
    "geography": "experience/src/neighborhoods/shijo-east/geography.json",
    "route_edges": "experience/evidence/realism-01/decision-materials/round3/route-edges.json",
    "cc_photos": "experience/evidence/realism-01/decision-materials/round3/cc-photos.json",
    "sight_facts": "experience/evidence/realism-01/decision-materials/round2/facts-route-sights.json",
    "commons_work": "artifacts/realism-01/decision-materials/round3/route-edges/work/commons_ranked.json",
    "texture": "experience/evidence/realism-01/qualification/texture/texture-density.json",
    "step1": "experience/evidence/realism-01/eye-level-references/result.json",
    "benchmark": "experience/sprints/realism-01/benchmark.md",
    "team": "experience/docs/team.md",
}

# 两段候选路段各自使用的路线边（从 1 开始编号）
STRETCH_EDGES = {"A": (1, 8), "B": (25, 54)}
STRETCH_NAMES = {
    "A": "Karasuma to Nishiki Market entrance",
    "B": "Shinkyogoku to Shijo Bridge",
}
# 图上采用的步行速度：设计者的判断，不是测量值
PACE_M_PER_S = 1.0
PICKED_SIGHTS = {
    "A": ["Shijo-Karasuma crossing", "Mitsui frontage", "Nishiki Market west entrance"],
    "B": ["Takase River at Shijo", "Pontocho south entrance", "Shijo Bridge"],
}
FAMILY_ORDER = ["cc0pd", "by", "bysa"]


def require(condition, message):
    # 任何一项核对不成立就停止，不带着错数继续
    if not condition:
        raise SystemExit(f"check failed: {message}")


def load_json(key):
    return json.loads((REPO / SOURCES[key]).read_text(encoding="utf-8"))


def whole(value):
    return f"{round(value):,}"


def clock(seconds):
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} min {rest} s"


def licence_family(label):
    # 许可证归为三类：无条件、署名、署名并相同方式共享
    text = label.strip()
    if text.startswith("CC0") or text.lower().startswith("public domain"):
        return "cc0pd"
    if text.startswith("CC BY-SA"):
        return "bysa"
    if text.startswith("CC BY"):
        return "by"
    raise SystemExit(f"check failed: licence outside the three families: {label!r}")


def squash(text):
    # 全角字符转半角并去掉空格，便于核对日文原文里的数字
    return unicodedata.normalize("NFKC", text).replace(" ", "")


class Numbers:
    def __init__(self):
        self.rows = {}

    def put(self, key, value, shown, source, field, how):
        require(key not in self.rows, f"number id used twice: {key}")
        self.rows[key] = {
            "value": value,
            "shown": shown,
            "file": SOURCES.get(source, source),
            "field": field,
            "how": how,
        }


def build():
    numbers = Numbers()
    checks = []

    def record(name, detail):
        checks.append({"check": name, "result": "holds", "detail": detail})

    # ---------- 路线与距离 ----------
    geography = load_json("geography")
    selected = geography["selectedRoute"]
    navigation = {edge["id"]: edge for edge in geography["navigation"]["edges"]}
    edge_lengths = [navigation[edge_id]["lengthMetres"] for edge_id in selected["edgeIds"]]
    require(len(edge_lengths) == 54, "the selected route has 54 edges")
    require(len(set(selected["nodeIds"])) == 55, "the selected route has 55 distinct nodes")
    marks = [0.0]
    for length in edge_lengths:
        marks.append(marks[-1] + length)
    require(abs(marks[-1] - selected["lengthMetres"]) < 1e-6, "edge lengths sum to selectedRoute.lengthMetres")

    route_edges = load_json("route_edges")
    listed = route_edges["edges"]
    require([edge["edge_id"] for edge in listed] == selected["edgeIds"], "route-edges.json lists the same 54 edges in the same order")
    worst = max(abs(edge["length_m"] - length) for edge, length in zip(listed, edge_lengths))
    require(worst <= 0.006, "route-edges.json lengths equal geography.json lengths after rounding")
    require(abs(route_edges["summary"]["total_length_m"] - marks[-1]) < 0.01, "both files give the same route length")
    record(
        "The two route files agree",
        f"54 edges in the same order; largest difference between a rounded and a full length {worst:.4f} m; "
        f"total {route_edges['summary']['total_length_m']} m against {marks[-1]:.3f} m",
    )

    def listed_sum(first, last):
        return round(sum(edge["length_m"] for edge in listed[first - 1:last]), 2)

    sight_nodes = {sight["id"]: sight["nodeId"] for sight in geography["sights"]}
    sight_index = {sight_id: selected["nodeIds"].index(node) for sight_id, node in sight_nodes.items()}
    require(
        sight_index == {
            "mitsui-frontage": 0, "nishiki-market": 8, "nishiki-tenmangu": 15,
            "takase-river": 41, "pontocho-entrance": 51, "shijo-bridge": 54,
        },
        "each sight sits at the route node expected",
    )

    a_first, a_last = STRETCH_EDGES["A"]
    b_first, b_last = STRETCH_EDGES["B"]
    require(sight_index["mitsui-frontage"] == a_first - 1, "A starts at the Mitsui frontage, the route's first node")
    require(sight_index["nishiki-market"] == a_last, "A ends at the Nishiki Market sight node")
    require(all("Karasuma to Takakura" in listed[n - 1]["street"] for n in range(1, 6)), "edges 1 to 5 are Shijo-dori, Karasuma to Takakura")
    require(all("Takakura-dori" in listed[n - 1]["street"] for n in (6, 7)), "edges 6 and 7 are Takakura-dori")
    require("Nishikikoji-dori" in listed[7]["street"], "edge 8 is the first piece of Nishikikoji-dori")
    require(all("Nishikikoji-dori" in listed[n - 1]["street"] for n in range(9, 16)), "edges 9 to 15 are the Nishikikoji market arcade")
    require(all("Shinkyogoku-dori" in listed[n - 1]["street"] for n in range(18, 25)), "edges 18 to 24 are the Shinkyogoku arcade")
    require("Shinkyogoku-dori" in listed[b_first - 2]["street"], "edge 24 is still Shinkyogoku-dori")
    require("Shinkyogoku to Kawaramachi" in listed[b_first - 1]["street"], "edge 25 is Shijo-dori from Shinkyogoku")
    require(sight_index["shijo-bridge"] == b_last, "B ends at the Shijo Bridge sight node")
    record(
        "Stretch A is route edges 1 to 8",
        f"from the route's first node (Mitsui frontage) to the Nishiki Market sight node: {marks[a_last]:.3f} m "
        f"(route-edges.json sum {listed_sum(a_first, a_last)} m)",
    )
    record(
        "Stretch B is route edges 25 to 54",
        f"from the Shinkyogoku corner on Shijo-dori to the Shijo Bridge sight node: {marks[b_last] - marks[b_first - 1]:.3f} m "
        f"(route-edges.json sum {listed_sum(b_first, b_last)} m)",
    )

    geo_route = "selectedRoute.edgeIds joined to navigation.edges[].lengthMetres"
    numbers.put("route.length_m", round(marks[-1], 2), whole(marks[-1]), "geography", "selectedRoute.lengthMetres",
                f"also route-edges.json summary.total_length_m = {route_edges['summary']['total_length_m']}")
    numbers.put("pace.m_per_s", PACE_M_PER_S, f"{PACE_M_PER_S:.1f}", "a judgement of the experience designer", "none",
                "a stroll; the real pace is tested in step 4 of the path")
    benchmark_text = (REPO / SOURCES["benchmark"]).read_text(encoding="utf-8")
    require("walk 1.4 m/s" in benchmark_text, "benchmark.md gives the camera a walk of 1.4 m/s")
    alt_pace = 1.4
    numbers.put("pace.alt_m_per_s", alt_pace, f"{alt_pace:.1f}", "benchmark", "table row Camera: 'walk 1.4 m/s'",
                "the only walking speed written down in the repository")

    stretch_span = {}
    for letter, (first, last) in STRETCH_EDGES.items():
        start, end = marks[first - 1], marks[last]
        length = end - start
        stretch_span[letter] = (start, end, length)
        edges_field = f"{geo_route}, edges {first} to {last}"
        numbers.put(f"{letter}.edge_first", first, str(first), "geography", "selectedRoute.edgeIds (1-based position)", "first route edge of the stretch")
        numbers.put(f"{letter}.edge_last", last, str(last), "geography", "selectedRoute.edgeIds (1-based position)", "last route edge of the stretch")
        numbers.put(f"{letter}.start_m", round(start, 2), whole(start), "geography", f"{geo_route}, edges 1 to {first - 1}" if first > 1 else "route start",
                    "distance from the route start to the first node of the stretch")
        numbers.put(f"{letter}.end_m", round(end, 2), whole(end), "geography", f"{geo_route}, edges 1 to {last}",
                    "distance from the route start to the last node of the stretch")
        numbers.put(f"{letter}.length_m", round(length, 2), whole(length), "geography", edges_field,
                    f"also route-edges.json edges[{first - 1}..{last - 1}].length_m, sum {listed_sum(first, last)}")
        seconds = length / PACE_M_PER_S
        numbers.put(f"{letter}.time", round(seconds, 1), clock(seconds), "geography", edges_field,
                    f"length divided by the pace of {PACE_M_PER_S} m/s; walking only, no stops; value in seconds")
        numbers.put(f"{letter}.alt_time", round(length / alt_pace, 1), clock(length / alt_pace), "geography", edges_field,
                    f"length divided by {alt_pace} m/s; value in seconds")

    positions = {sight_id: marks[index] for sight_id, index in sight_index.items()}
    sight_order = ["mitsui-frontage", "nishiki-market", "nishiki-tenmangu", "takase-river", "pontocho-entrance", "shijo-bridge"]
    for n, sight_id in enumerate(sight_order, start=1):
        numbers.put(f"sight{n}.pos_m", round(positions[sight_id], 2), whole(positions[sight_id]), "geography",
                    f"sights[id={sight_id}].nodeId found in selectedRoute.nodeIds at index {sight_index[sight_id]}",
                    "sum of the edge lengths before that node")
    a_start, a_end, a_length = stretch_span["A"]
    b_start, b_end, b_length = stretch_span["B"]
    numbers.put("A.sight_count", 2, "2", "geography", "sights[] whose node lies on edges 1 to 8",
                "Mitsui frontage at its start and Nishiki Market at its end")
    numbers.put("B.sight_count", 3, "3", "geography", "sights[] whose node lies on edges 25 to 54",
                "Takase River, Pontocho entrance and Shijo Bridge")
    for sight_id in sight_order:
        inside_a = a_start - 1e-6 <= positions[sight_id] <= a_end + 1e-6
        inside_b = b_start - 1e-6 <= positions[sight_id] <= b_end + 1e-6
        require(inside_a == (sight_id in ("mitsui-frontage", "nishiki-market")), f"{sight_id}: on A or not, as stated")
        require(inside_b == (sight_id in ("takase-river", "pontocho-entrance", "shijo-bridge")), f"{sight_id}: on B or not, as stated")
    numbers.put("A.sights_gap_m", round(positions["nishiki-market"] - positions["mitsui-frontage"], 2),
                whole(positions["nishiki-market"] - positions["mitsui-frontage"]), "geography",
                "sights mitsui-frontage and nishiki-market", "distance along the route between the two sights of A")
    first_in = positions["takase-river"] - b_start
    numbers.put("B.first_sight_in_m", round(first_in, 2), whole(first_in), "geography", "sights takase-river; start of edge 25",
                "distance from the start of B to its first sight")
    span = positions["shijo-bridge"] - positions["takase-river"]
    numbers.put("B.sights_span_m", round(span, 2), whole(span), "geography", "sights takase-river and shijo-bridge",
                "distance along the route from the first to the last sight of B")
    for n, sight_id in ((4, "takase-river"), (5, "pontocho-entrance"), (6, "shijo-bridge")):
        numbers.put(f"sight{n}.in_m", round(positions[sight_id] - b_start, 2), whole(positions[sight_id] - b_start), "geography",
                    f"sights {sight_id}; start of edge 25", "distance from the start of B")
    between = b_start - a_end
    numbers.put("between.length_m", round(between, 2), whole(between), "geography", f"{geo_route}, edges 9 to 24",
                "the part of the route that lies in neither stretch")

    corner = marks[5]
    numbers.put("A.corner_m", round(corner, 2), whole(corner), "geography", f"{geo_route}, edges 1 to 5",
                "where route-edges.json edges[].street changes from Shijo-dori to Takakura-dori")

    # ---------- 沿途照片：Commons（按边的原始计数与工作记录） ----------
    hollow_edges = [n for n in range(a_first, a_last + 1)
                    if listed[n - 1]["commons_within_40m"] == 0 and listed[n - 1]["best_open_image"].startswith("none")]
    require(hollow_edges == [6], "edge 6 is the only edge of A with no open photograph")
    bare_on_b = [n for n in range(b_first, b_last + 1) if listed[n - 1]["commons_within_40m"] == 0]
    require(bare_on_b == [], "no edge of B has a Commons count of zero")
    hollow_from, hollow_to = marks[5], marks[6]
    numbers.put("A.hollow_from_m", round(hollow_from, 2), whole(hollow_from), "geography", f"{geo_route}, edges 1 to 5", "start of edge 6")
    numbers.put("A.hollow_to_m", round(hollow_to, 2), whole(hollow_to), "geography", f"{geo_route}, edges 1 to 6", "end of edge 6")
    numbers.put("A.hollow_length_m", listed[5]["length_m"], whole(listed[5]["length_m"]), "route_edges",
                "edges[5].length_m, with edges[5].commons_within_40m = 0 and edges[5].best_open_image = 'none: ...'",
                "the one edge of A with no open photograph within 40 m of its midpoint and an empty Panoramax box; "
                "the file notes that 40 m from the midpoint does not reach the ends of a long edge")
    numbers.put("commons.radius_m", 40, "40", "route_edges", "method_and_limits: 'generator=geosearch, radius 40 m ... at each midpoint'",
                "search radius around the midpoint of each edge")
    min_b = min(listed[n - 1]["commons_within_40m"] for n in range(b_first, b_last + 1))
    numbers.put("commons.B.min_per_edge", min_b, str(min_b), "route_edges", "edges[24..53].commons_within_40m (minimum)",
                "smallest raw count on any edge of B")

    work = load_json("commons_work")
    for n in range(1, 55):
        require(len(work["per_edge"][str(n)]) == listed[n - 1]["commons_within_40m"],
                f"work record and route-edges.json agree on the count of edge {n}")
    stated = re.search(r"621 unique files: ([^;]+);", route_edges["method_and_limits"])
    require(stated is not None, "route-edges.json states the licence breakdown of its 621 files")
    stated_counts = {}
    for part in stated.group(1).split(","):
        label, count = part.strip().rsplit(" ", 1)
        stated_counts[label] = int(count)
    work_counts = {}
    for row in work["files"].values():
        label = "PD" if row["lic"].lower().startswith("public domain") else row["lic"]
        work_counts[label] = work_counts.get(label, 0) + 1
    require(len(work["files"]) == 621 and work_counts == stated_counts,
            "the work record holds the same 621 files with the same licences as route-edges.json states")
    record(
        "The Commons work record matches the committed file",
        "for all 54 edges the number of files listed equals commons_within_40m; 621 files with the licence breakdown "
        "stated in route-edges.json method_and_limits",
    )

    extract = {}
    commons = {}
    for letter, (first, last) in STRETCH_EDGES.items():
        near = {}
        for n in range(first, last + 1):
            for row in work["per_edge"][str(n)]:
                near.setdefault(str(row["pageid"]), []).append(n)
        families = {key: 0 for key in FAMILY_ORDER}
        restaurant = 0
        rows = []
        for pageid, edges in near.items():
            info = work["files"][pageid]
            family = licence_family(info["lic"])
            families[family] += 1
            titled = "restaurant" in info["title"].lower()
            restaurant += int(titled)
            if titled:
                require(family == "cc0pd", "every file titled Restaurant is CC0 or public domain")
            rows.append({"pageid": int(pageid), "title": info["title"], "licence": info["lic"], "family": family,
                         "restaurant_in_title": titled, "edges": edges})
        raw = sum(listed[n - 1]["commons_within_40m"] for n in range(first, last + 1))
        commons[letter] = {"total": len(near), "families": families, "restaurant": restaurant, "raw_sum": raw}
        extract[letter] = rows
        work_field = f"per_edge['{first}'..'{last}'][].pageid, counted once per file"
        numbers.put(f"commons.{letter}.total", len(near), whole(len(near)), "commons_work", work_field,
                    f"unique files; the per-edge counts in route-edges.json edges[{first - 1}..{last - 1}].commons_within_40m "
                    f"add up to {raw} because one file can lie within 40 m of several edges")
        for family in FAMILY_ORDER:
            numbers.put(f"commons.{letter}.{family}", families[family], whole(families[family]), "commons_work",
                        f"{work_field}; files[pageid].lic", "licence as Wikimedia Commons states it, grouped into three families")
        numbers.put(f"commons.{letter}.restaurant", restaurant, whole(restaurant), "commons_work",
                    f"{work_field}; files[pageid].title contains 'Restaurant' (any letter case)",
                    "a count of titles, not of what the photographs show; all of these files are CC0")
    require(commons["A"]["families"]["cc0pd"] >= commons["A"]["restaurant"], "restaurant-titled files fit inside the CC0 count of A")

    # ---------- 景点处挑出的照片：Flickr ----------
    cc_photos = load_json("cc_photos")
    by_sight = {entry["sight"]: entry["candidates"] for entry in cc_photos["by_sight"]}
    picked = {}
    for letter, sight_names in PICKED_SIGHTS.items():
        unique = {}
        per_sight_night = {}
        for name in sight_names:
            night_here = set()
            for candidate in by_sight[name]:
                require(candidate["eye_level"] is True, "every listed candidate is marked eye level")
                unique.setdefault(candidate["url"], candidate)
                if candidate["night"]:
                    night_here.add(candidate["url"])
            per_sight_night[name] = night_here
        families = {key: 0 for key in FAMILY_ORDER}
        nights = {key: 0 for key in FAMILY_ORDER}
        for candidate in unique.values():
            family = licence_family(candidate["licence"])
            families[family] += 1
            nights[family] += int(bool(candidate["night"]))
        listed_count = sum(len(by_sight[name]) for name in sight_names)
        picked[letter] = {"total": len(unique), "families": families, "nights": nights,
                          "listed": listed_count, "per_sight_night": per_sight_night}
        field = "by_sight[sight in " + ", ".join(sight_names) + "].candidates[], counted once per url"
        numbers.put(f"picked.{letter}.total", len(unique), whole(len(unique)), "cc_photos", field,
                    f"{listed_count} rows are listed; a photograph listed under two sights counts once")
        numbers.put(f"picked.{letter}.night", sum(nights.values()), whole(sum(nights.values())), "cc_photos",
                    field + "; candidates[].night = true", "night as the file judged it from the image, blue hour and lit dusk included")
        for family in FAMILY_ORDER:
            numbers.put(f"picked.{letter}.{family}", families[family], whole(families[family]), "cc_photos",
                        field + "; candidates[].licence", "licence as the Flickr page showed it, grouped into three families")
            numbers.put(f"picked.{letter}.{family}_night", nights[family], whole(nights[family]), "cc_photos",
                        field + "; candidates[].licence and candidates[].night", "night photographs in that family")
    # 图上关于这批照片的说法，要在文件自己的方法说明里找得到
    picked_method = cc_photos["method_and_limits"]
    for phrase in ("Read-only run on 19 Dec 2026",
                   "'Eye level' means taken from standing height on the street, bank or bridge deck",
                   "'Night' includes blue hour and lit dusk, judged from the image",
                   "Several candidates show identifiable people"):
        require(phrase in picked_method, f"cc-photos.json says: {phrase}")
    corner_night = picked["A"]["per_sight_night"]["Shijo-Karasuma crossing"] | picked["A"]["per_sight_night"]["Mitsui frontage"]
    require(len(picked["A"]["per_sight_night"]["Nishiki Market west entrance"]) == 0
            and len(corner_night) == sum(picked["A"]["nights"].values()),
            "all night photographs of A are at the Karasuma corner")
    for key, name in (("takase", "Takase River at Shijo"), ("pontocho", "Pontocho south entrance"), ("bridge", "Shijo Bridge")):
        count = len(picked["B"]["per_sight_night"][name])
        numbers.put(f"picked.B.night_{key}", count, whole(count), "cc_photos",
                    f"by_sight[sight={name}].candidates[].night = true", "night photographs listed under that sight")
    require(sum(len(picked["B"]["per_sight_night"][name]) for name in PICKED_SIGHTS["B"]) == sum(picked["B"]["nights"].values()),
            "the night photographs of B split over its three sights without overlap")

    # ---------- 开放城市模型：核对技术美术的数字 ----------
    texture = load_json("texture")
    model = {}
    for letter, (first, last) in STRETCH_EDGES.items():
        near = [obj for obj in texture["objects"] if any(first <= n <= last for n in obj["edgeOrdinals"])]
        by_lod = {}
        for obj in near:
            density = obj["lowerEightMetresSourceRelative"]["areaWeighted"]["geometricMeanTexelsPerMetre"]["p50"]
            by_lod.setdefault(obj["lod"], []).append((density, obj["edgeOrdinals"]))
        require(set(by_lod) <= {2, 3}, "only LOD2 and LOD3 buildings lie near the stretch")
        model[letter] = by_lod
    require(len(model["A"][2]) == 60 and 3 not in model["A"], "A: 60 buildings within 25 m, all LOD2")
    require(len(model["B"][2]) == 84 and len(model["B"][3]) == 4, "B: 84 LOD2 and 4 LOD3 buildings within 25 m")
    texture_field = "objects[] whose edgeOrdinals touch the stretch; lod; lowerEightMetresSourceRelative.areaWeighted.geometricMeanTexelsPerMetre.p50"
    for letter in ("A", "B"):
        median = statistics.median(density for density, _ in model[letter][2])
        numbers.put(f"model.{letter}.lod2", len(model[letter][2]), whole(len(model[letter][2])), "texture", texture_field,
                    "LOD2 buildings within 25 m of the stretch")
        numbers.put(f"model.{letter}.texel_cm", round(100 / median, 2), whole(100 / median), "texture", texture_field,
                    f"100 cm divided by the median of {median:.2f} texels per metre in the lowest 8 m")
    lod3_median = statistics.median(density for density, _ in model["B"][3])
    numbers.put("model.B.lod3", 4, "4", "texture", texture_field, "LOD3 buildings within 25 m of B")
    numbers.put("model.B.lod3_texel_cm", round(100 / lod3_median, 2), f"{100 / lod3_median:.1f}", "texture", texture_field,
                f"100 cm divided by the median of {lod3_median:.2f} texels per metre")
    fine_first = min(min(n for n in ordinals if b_first <= n <= b_last) for _, ordinals in model["B"][3])
    fine_last = max(max(n for n in ordinals if b_first <= n <= b_last) for _, ordinals in model["B"][3])
    require((fine_first, fine_last) == (46, 54), "the LOD3 buildings lie beside edges 46 to 54")
    fine_from = marks[fine_first - 1]
    numbers.put("B.fine_from_m", round(fine_from, 2), whole(fine_from), "geography", f"{geo_route}, edges 1 to {fine_first - 1}",
                "start of the first edge that has a LOD3 building within 25 m")
    numbers.put("B.fine_length_m", round(b_end - fine_from, 2), whole(b_end - fine_from), "geography",
                f"{geo_route}, edges {fine_first} to {fine_last}",
                "length of the edges that have a LOD3 building within 25 m (texture-density.json objects[].edgeOrdinals); "
                "three of the four buildings touch only edges 50 to 54")

    step1 = load_json("step1")
    per_stretch = step1["plateau"]["per_stretch"]
    for phrase in ("route edges 1 to 8, 379.8 m", "60 buildings within 25 m, all LOD2", "route edges 25 to 54, 420.0 m",
                   "88 buildings within 25 m, 84 LOD2 and 4 LOD3", "beside edges 46 to 54"):
        require(phrase in per_stretch, f"the technical artist's record says: {phrase}")
    record(
        "The technical artist's edges, lengths and building counts hold",
        "recomputed from geography.json and texture-density.json: A = edges 1 to 8, "
        f"{a_length:.2f} m, 60 LOD2 buildings; B = edges 25 to 54, {b_length:.2f} m, 84 LOD2 and 4 LOD3 buildings beside edges 46 to 54",
    )
    # 图上"今天能用什么来做"各行的措辞，都要在技术美术的记录里找得到原话
    without_capture = step1["without_capture"]
    for phrase in ("the nearest is a dated photo walk, not explorable 3D",
                   "A splat of the Naginata-hoko float on Shijo exists but is one object and view only",
                   "shown as a mesh with date and source stated",
                   "That splat has no licence: it can be linked",
                   "No open 360 frame exists on this stretch",
                   "neither reaches a bar set by R1, R2 or R3 without a capture on foot",
                   "night has no source on either"):
        require(phrase in without_capture, f"the technical artist's record says: {phrase}")
    require("no open walking video of the route was found" in json.dumps(step1, ensure_ascii=False),
            "the technical artist's record says no open walking video was found")
    team_text = (REPO / SOURCES["team"]).read_text(encoding="utf-8")
    require("| 1 | Which stretch is next? | The east stretch" in team_text, "team.md gives the east stretch as the default for question 1")
    require("| 6 | May our 3D be built from share-alike photographs" in team_text, "team.md lists share-alike as open question 6")
    require("Nobody can film in Kyoto for now (owner, 28 December 2026)" in team_text, "team.md records that nobody can film in Kyoto for now")
    record(
        "The wording of the build rows, of the default and of the open questions is in the records",
        "seven phrases found in the technical artist's without_capture text, one in the record as a whole, "
        "and three rows of the open questions table found in team.md (questions 1, 6 and 8)",
    )

    # ---------- 开放 360 照片与过街处 ----------
    require(sum(listed[n - 1]["panoramax_360"] for n in range(a_first, a_last + 1)) == 4 and listed[0]["panoramax_360"] == 4,
            "the four open 360 frames of A are all in the box of edge 1")
    require(sum(listed[n - 1]["panoramax_360"] for n in range(b_first, b_last + 1)) == 0, "B has no open 360 frame")
    require(route_edges["summary"]["edges_with_open_360"] == 1, "one edge of the route has open 360 frames")
    offset = re.search(r"nearest 360 ([0-9.]+) m", listed[0]["panoramax_dates"])
    require(offset is not None and "car-roof" in listed[0]["panoramax_dates"], "edge 1: car-roof 360 frames and their distance")
    numbers.put("open360.A.count", 4, "4", "route_edges", "edges[0].panoramax_360", "Panoramax frames with a 360 degree field of view in the search box of edge 1")
    numbers.put("open360.A.offset_m", float(offset.group(1)), whole(float(offset.group(1))), "route_edges",
                "edges[0].panoramax_dates: 'nearest 360 25.4 m'", "distance from the path to the nearest of those frames")
    crossing_edge = next(n for n in range(b_first, b_last + 1)
                         if "crossing" in listed[n - 1]["street"].lower() and "Kawaramachi" in listed[n - 1]["street"])
    require(crossing_edge == 31, "edge 31 is the crossing over Kawaramachi-dori")
    numbers.put("B.crossing_m", round(marks[crossing_edge - 1], 2), whole(marks[crossing_edge - 1]), "geography",
                f"{geo_route}, edges 1 to {crossing_edge - 1}", "start of the marked crossing over Kawaramachi-dori (route-edges.json edges[30].street)")

    # ---------- 景点说明里的数字 ----------
    facts = load_json("sight_facts")["sights"]

    def fact(sight, item):
        return facts[sight]["facts"][item]["fact"]

    require("長刀鉾町" in fact(2, 0) and "山鉾巡行の先頭を受け持つ鉾" in fact(2, 1), "Mitsui frontage: the block of the float that leads the procession")
    require("it was in 1615 that Nishiki market was born" in fact(3, 6), "Nishiki Market: born in 1615")
    require("stretches approximately 390 meters" in fact(3, 5), "Nishiki Market: about 390 m")
    require("The west route sight is therefore at the Takakura end" in fact(3, 7), "Nishiki Market: the route sight is its west end")
    require("慶長十九(一六一四)年" in squash(fact(5, 0)), "Takase River: opened in Keicho 19 (1614)")
    require("L=490m" in squash(fact(6, 0)) and "W=1.6~4.4m" in squash(fact(6, 0)), "Pontocho: 490 m long, 1.6 to 4.4 m wide")
    require("康治元年(1142年)に初めて架橋" in squash(fact(7, 0)), "Shijo Bridge: first bridged in 1142")
    require("昭和17年に現在の鋼連続桁橋に改築" in squash(fact(7, 0)), "Shijo Bridge: rebuilt in Showa 17")
    facts_field = "sights[{}].facts[{}].fact"
    numbers.put("fact.nishiki_year", 1615, "1615", "sight_facts", facts_field.format(3, 6), "quote: 'it was in 1615 that Nishiki market was born'")
    numbers.put("fact.nishiki_length_m", 390, "390", "sight_facts", facts_field.format(3, 5), "quote: 'stretches approximately 390 meters from east to west'")
    numbers.put("fact.takase_year", 1614, "1614", "sight_facts", facts_field.format(5, 0), "the source writes the year in kanji numerals, read here as 1614")
    numbers.put("fact.pontocho_length_m", 490, "490", "sight_facts", facts_field.format(6, 0), "road length as the city leaflet states it")
    numbers.put("fact.pontocho_width_min_m", 1.6, "1.6", "sight_facts", facts_field.format(6, 0), "road width, smallest")
    numbers.put("fact.pontocho_width_max_m", 4.4, "4.4", "sight_facts", facts_field.format(6, 0), "road width, largest")
    numbers.put("fact.bridge_first_year", 1142, "1142", "sight_facts", facts_field.format(7, 0), "year of the first bridge as the city leaflet states it")
    numbers.put("fact.bridge_rebuilt_year", 1942, "1942", "sight_facts", facts_field.format(7, 0),
                "the source gives Showa 17; converted here to 1942")

    # ---------- 图上的文字（数字一律用花括号里的编号引用） ----------
    text = {
        "kicker": "STEP 2 OF THE PATH · 28 DEC 2026",
        "title": "Which stretch next?",
        "lead": "Two candidates on the {route.length_m} m Shijo route in Kyoto. Choose A or B.",
        "stats_A": "{A.length_m} m · {A.time} · {A.sight_count} sights",
        "stats_B": "{B.length_m} m · {B.time} · {B.sight_count} sights",
        "header_mini": "The bar in each box shows where the stretch lies on the route, start at the left. Dots are its sights.",
        "pace_note": "Times are for walking only, at {pace.m_per_s} m per second: a stroll. This pace is a judgement; step 4 "
                     "tests it. At the benchmark's {pace.alt_m_per_s} m per second: A {A.alt_time}, B {B.alt_time}.",
        "map_heading": "The route, to scale",
        "map_note": "The route is unrolled into a straight line. Its start, the west end, is at the top. Every mark "
                    "sits at its true distance from the start.",
        "map_big_A": "{A.length_m} m",
        "map_small_A": "{A.time} at a stroll",
        "map_big_B": "{B.length_m} m",
        "map_small_B": "{B.time} at a stroll",
        "map_corner": "Corner into Takakura-dori · {A.corner_m} m",
        "map_hollow": "Hollow: no open photograph, {A.hollow_length_m} m",
        "map_between_1": "In neither choice: {between.length_m} m",
        "map_between_2": "The Nishiki Market arcade, then the Shinkyogoku arcade.",
        "map_start_B": "Shinkyogoku corner · {B.start_m} m",
        "map_crossing": "Kawaramachi crossing · {B.crossing_m} m",
        "map_fine": "Dark bar on the left: finer city model, last {B.fine_length_m} m",
        "sights_heading": "Where the sights fall",
        "sights_note": "Both strips are drawn to one scale.",
        "strip_A": "{A.sights_gap_m} m with no sight between its two ends",
        "strip_B_1": "{B.first_sight_in_m} m before the first sight",
        "strip_B_2": "then {B.sight_count} sights within {B.sights_span_m} m",
        "sight_list_note": "Notes from the team's facts file. The Kyoto editor has not checked them.",
        "photos_heading": "Open photographs",
        "photos_note_1": "Licences are as the source pages show them. The licensing reviewer has confirmed none yet, "
                         "so every licence here is marked unreviewed.",
        "photos_note_2": "CC0 or public domain: free to use, no credit required. CC BY: credit the author. CC BY-SA: credit "
                         "the author, and what is built from it must be shared under the same licence.",
        "photos_note_3": "Share-alike is your open question 6. A no would remove the CC BY-SA rows below.",
        "set1_heading": "Along the path",
        "set1_note": "Wikimedia Commons files geotagged within {commons.radius_m} m of the middle of each piece of the "
                     "path. Raw counts: nobody judged what they show, or whether it is night.",
        "set1_all": "All files",
        "set1_pale": "Pale part: files titled \"Restaurant\". A {commons.A.restaurant}, B {commons.B.restaurant}.",
        "set1_gap": "A has none beside its {A.hollow_length_m} m on Takakura-dori. Every part of B has "
                    "{commons.B.min_per_edge} or more nearby.",
        "set2_heading": "Picked at the sights",
        "set2_note": "Flickr photographs that an agent looked at on 19 Dec 2026, all taken at eye level. One square is "
                     "one photograph. Black with a white dot: night.",
        "set2_people": "Several of these photographs show people who can be recognised. A licence does not cover that.",
        "set2_total_A": "A: {picked.A.total} photographs, {picked.A.night} at night.",
        "set2_total_B": "B: {picked.B.total} photographs, {picked.B.night} at night.",
        "set2_night_title": "Where the night photographs are",
        "set2_night_A": "A: all {picked.A.night} at the Karasuma corner.",
        "set2_night_B": "B: Takase River {picked.B.night_takase}, Pontocho {picked.B.night_pontocho}, "
                        "Shijo Bridge {picked.B.night_bridge}.",
        "build_heading": "What it can be built from today",
        "build_note": "Findings of the technical artist, 28 Dec 2026. Nobody can film in Kyoto for now, so this is "
                      "all there is to build from.",
        "build_legend_full": "It exists, and its source calls it open (licence unreviewed).",
        "build_legend_half": "It exists, to view only.",
        "build_legend_empty": "None.",
        "build_both": "Either way: neither stretch reaches the step 1 references without a capture on foot.",
        "case_heading": "The case for and against",
        "case_tag": "JUDGEMENT. These lines are how the experience designer, an agent, reads the facts above.",
        "case_for": "For",
        "case_against": "Against",
        "case_default": "If you do not choose, the team's default is B.",
        "case_pick": "The designer's pick, a judgement: B. It has more to see and more to build from at its end. "
                     "Its cost is a slow first {B.first_sight_in_m} m.",
        "foot_1": "A is route edges {A.edge_first} to {A.edge_last}. B is route edges {B.edge_first} to {B.edge_last}.",
        "foot_2": "Every number here is in stretch-choice.json, with its source file and field.",
        "foot_3": "Drawn and checked by code. Nobody has looked at this picture before you.",
    }

    sights = [
        {"n": 1, "id": "mitsui-frontage", "name": "Mitsui frontage", "pos": "sight1.pos_m", "stretch": "A",
         "where": "A, at the start",
         "note": "Its block is home to Naginata-boko, the float that leads the float procession every year.",
         "note_source": [facts_field.format(2, 0), facts_field.format(2, 1), facts_field.format(2, 2)]},
        {"n": 2, "id": "nishiki-market", "name": "Nishiki Market entrance", "pos": "sight2.pos_m", "stretch": "A",
         "where": "A, at the end",
         "note": "The market was born in {fact.nishiki_year} and runs about {fact.nishiki_length_m} m east from here.",
         "note_source": [facts_field.format(3, 5), facts_field.format(3, 6), facts_field.format(3, 7)]},
        {"n": 3, "id": "nishiki-tenmangu", "name": "Nishiki Tenmangu", "pos": "sight3.pos_m", "stretch": None,
         "where": "in neither choice", "note": "", "note_source": []},
        {"n": 4, "id": "takase-river", "name": "Takase River", "pos": "sight4.pos_m", "stretch": "B",
         "where": "B, {sight4.in_m} m in",
         "note": "A canal opened in {fact.takase_year}.",
         "note_source": [facts_field.format(5, 0)]},
        {"n": 5, "id": "pontocho-entrance", "name": "Pontocho entrance", "pos": "sight5.pos_m", "stretch": "B",
         "where": "B, {sight5.in_m} m in",
         "note": "A lane {fact.pontocho_length_m} m long and {fact.pontocho_width_min_m} to {fact.pontocho_width_max_m} m wide.",
         "note_source": [facts_field.format(6, 0)]},
        {"n": 6, "id": "shijo-bridge", "name": "Shijo Bridge", "pos": "sight6.pos_m", "stretch": "B",
         "where": "B, at the end",
         "note": "First bridged in {fact.bridge_first_year}; rebuilt in {fact.bridge_rebuilt_year}.",
         "note_source": [facts_field.format(7, 0)]},
    ]

    licence_families = [
        {"id": "cc0pd", "label": "CC0 / public domain", "review": "unreviewed"},
        {"id": "by", "label": "CC BY", "review": "unreviewed"},
        {"id": "bysa", "label": "CC BY-SA", "review": "unreviewed"},
    ]

    step1_field = "plateau.per_stretch, plateau.finding, open_walking_video.finding, without_capture"
    build_rows = [
        {"label": "Open city model, as blocks (LOD2)",
         "A": {"state": "full", "text": "{model.A.lod2} buildings. Skin from aerial photographs: one dot of colour per {model.A.texel_cm} cm."},
         "B": {"state": "full", "text": "{model.B.lod2} buildings of the same kind: one dot of colour per {model.B.texel_cm} cm."}},
        {"label": "Finer open city model (LOD3)",
         "A": {"state": "empty", "text": "None."},
         "B": {"state": "full", "text": "{model.B.lod3} buildings beside the last {B.fine_length_m} m: one dot of colour per {model.B.lod3_texel_cm} cm."}},
        {"label": "Open 360 photographs",
         "A": {"state": "full", "text": "{open360.A.count}, from a car roof at the Karasuma corner, {open360.A.offset_m} m off the path."},
         "B": {"state": "empty", "text": "None."}},
        {"label": "Open walking video",
         "A": {"state": "empty", "text": "None found."},
         "B": {"state": "empty", "text": "None found."}},
        {"label": "A capture at night",
         "A": {"state": "empty", "text": "None."},
         "B": {"state": "empty", "text": "None."}},
        {"label": "A splat made by someone else",
         "A": {"state": "half", "text": "The Naginata-boko float on Shijo: one object, view only."},
         "B": {"state": "half", "text": "The Pontocho lane. No licence: it can be linked, not copied."}},
        {"label": "Nearest result today: a judgement of the technical artist",
         "A": {"state": "none", "text": "A photo walk, each photograph dated. Not explorable 3D."},
         "B": {"state": "none", "text": "The same photo walk, plus a 3D corner from the finer model in the last {B.fine_length_m} m."}},
    ]

    case = {
        "A": {
            "for": [
                "Starts where the route starts.",
                "Ends at the market door, so the market can follow.",
                "The route's only open 360 photographs, at its first corner.",
            ],
            "against": [
                "No sight between its two ends.",
                "{A.hollow_length_m} m with no open photograph.",
                "City model: blocks only.",
                "Night photographs only at its start.",
            ],
        },
        "B": {
            "for": [
                "{B.sight_count} sights close together at the end.",
                "The only finer city model, beside its last {B.fine_length_m} m.",
                "Night photographs at all {B.sight_count} sights.",
                "More open photographs along the path.",
            ],
            "against": [
                "No sight in its first {B.first_sight_in_m} m.",
                "Starts in the middle of the route.",
                "No open 360 photograph.",
                "The Pontocho splat has no licence: link only.",
            ],
        },
    }

    def edge_rows(first, last):
        rows = []
        for n in range(first, last + 1):
            edge = listed[n - 1]
            licence = re.search(r"\| licence ([^|]+) \|", edge["best_open_image"])
            rows.append({
                "edge": n,
                "from_m": round(marks[n - 1], 2),
                "to_m": round(marks[n], 2),
                "length_m": edge["length_m"],
                "street": edge["street"],
                "commons_within_40m": edge["commons_within_40m"],
                "panoramax_360": edge["panoramax_360"],
                "best_open_image_licence": licence.group(1).strip() if licence else "none",
            })
        return rows

    def photo_summary(letter):
        return {
            "licence_review": "unreviewed: licences are as the source pages show them",
            "along_the_path_commons": {
                "source": SOURCES["commons_work"],
                "unique_files": commons[letter]["total"],
                "by_family": commons[letter]["families"],
                "titled_restaurant": commons[letter]["restaurant"],
                "per_edge_counts_add_up_to": commons[letter]["raw_sum"],
                "night": "not judged in this set",
            },
            "picked_at_the_sights_flickr": {
                "source": SOURCES["cc_photos"],
                "unique_photographs": picked[letter]["total"],
                "rows_listed": picked[letter]["listed"],
                "by_family": picked[letter]["families"],
                "night_by_family": picked[letter]["nights"],
                "night_by_sight": {name: len(urls) for name, urls in picked[letter]["per_sight_night"].items()},
            },
        }

    stretches = {
        "A": {
            "name": STRETCH_NAMES["A"],
            "from": "Shijo-Karasuma, at the Mitsui frontage (route start)",
            "to": "Nishiki Market west entrance, at Takakura-dori",
            "edges": [a_first, a_last],
            "start_m": round(a_start, 2), "end_m": round(a_end, 2), "length_m": round(a_length, 2),
            "pace_m_per_s": PACE_M_PER_S, "minutes": round(a_length / PACE_M_PER_S / 60, 2),
            "sights": [f"{sight['name']}, at {numbers.rows[sight['pos']]['shown']} m" for sight in sights if sight["stretch"] == "A"],
            "open_photographs": photo_summary("A"),
            "edge_rows": edge_rows(a_first, a_last),
        },
        "B": {
            "name": STRETCH_NAMES["B"],
            "from": "Shinkyogoku corner on Shijo-dori",
            "to": "Shijo Bridge, the viewpoint on the bridge (route end)",
            "edges": [b_first, b_last],
            "start_m": round(b_start, 2), "end_m": round(b_end, 2), "length_m": round(b_length, 2),
            "pace_m_per_s": PACE_M_PER_S, "minutes": round(b_length / PACE_M_PER_S / 60, 2),
            "sights": [f"{sight['name']}, at {numbers.rows[sight['pos']]['shown']} m" for sight in sights if sight["stretch"] == "B"],
            "open_photographs": photo_summary("B"),
            "edge_rows": edge_rows(b_first, b_last),
        },
    }

    unique_shijo_a = len({str(row["pageid"]) for n in range(1, 6) for row in work["per_edge"][str(n)]})
    unique_fine_b = len({str(row["pageid"]) for n in range(fine_first, fine_last + 1) for row in work["per_edge"][str(n)]})
    differences = [
        {"point": "Edges and lengths",
         "technical_artist": "A = route edges 1 to 8, 379.8 m; B = route edges 25 to 54, 420.0 m",
         "this_check": f"confirmed: A = {a_length:.2f} m, B = {b_length:.2f} m, from geography.json and route-edges.json",
         "verdict": "agree"},
        {"point": "City model",
         "technical_artist": "A: 60 buildings, all LOD2; B: 84 LOD2 and 4 LOD3 beside edges 46 to 54, about 90 m",
         "this_check": f"confirmed from texture-density.json; edges 46 to 54 measure {b_end - fine_from:.1f} m, and three of the four LOD3 "
                       "buildings touch only edges 50 to 54",
         "verdict": "agree"},
        {"point": "Open stills along A",
         "technical_artist": "open stills line Shijo on the first 242 m (16 to 113 Commons photographs within 40 m of each edge)",
         "this_check": f"the per-edge counts overlap: they add up to {commons['A']['raw_sum']} but name {commons['A']['total']} files, "
                       f"and {commons['A']['restaurant']} of those have 'Restaurant' in the title; B has {commons['B']['total']} files, "
                       f"{commons['B']['restaurant']} titled 'Restaurant'",
         "verdict": "disagree: A is thinner in street views than the raw counts suggest"},
        {"point": "Open 360 frames on A",
         "technical_artist": "open 360 frames cover 95 m of 380 m and only from a car roof",
         "this_check": "route-edges.json puts all four in the corner of edge 1's search box on Karasuma-dori, the nearest "
                       f"{float(offset.group(1))} m from the path, and says none shows the north sidewalk; within 25 m of the path it counts 0",
         "verdict": "disagree on wording: one opening view at the corner, not 95 m of cover"},
        {"point": "Night",
         "technical_artist": "night has no source on either stretch",
         "this_check": f"true for a capture to build from; but openly licensed night stills are listed: {sum(picked['A']['nights'].values())} "
                       f"on A, all at the Karasuma corner, and {sum(picked['B']['nights'].values())} on B across its three sights (cc-photos.json)",
         "verdict": "agree for a night walk; stills exist"},
        {"point": "Densest stills",
         "technical_artist": "B's last 90 m has the densest open stills of the route (36 to 93 within 40 m of each edge)",
         "this_check": f"the highest per-edge counts are on A (113 and 98, the restaurant series); per metre of path B's last "
                       f"{b_end - fine_from:.0f} m has {unique_fine_b} files against {unique_shijo_a} on A's {corner:.0f} m of Shijo-dori",
         "verdict": "agree once the restaurant series is set aside"},
    ]

    document = {
        "about": {
            "what": "Data behind stretch-choice.png, the step 2 picture that compares the two candidate stretches.",
            "made_on": "2026-12-28",
            "made_by": "experience-designer role, an agent",
            "how_to_correct": "Edit this file and run draw_stretch_choice.py: it draws the picture again from this file alone and "
                              "repeats every layout check. build_stretch_data.py rebuilds this file from the sources and replaces hand "
                              "edits; it refuses to do so without --overwrite.",
            "who_has_looked": "Nobody has looked at the picture or at any photograph counted here. Everything was checked by numbers and code.",
        },
        "picture": {
            "file": "stretch-choice.png",
            "width_px": 1080,
            "route_px_per_m": 1.5,
            "strip_px_per_m": 1.9,
            "bar_px_per_file": 3.3,
            "squares_per_row": 17,
        },
        "sources": SOURCES,
        "numbers": numbers.rows,
        "literal_words_with_digits": {
            "1": "step 1 of the path",
            "2": "step 2 of the path",
            "4": "step 4 of the path",
            "6": "question 6 in the team's list of questions open with the owner",
            "19": "day of the month in a date",
            "28": "day of the month in a date",
            "2026": "year in a date",
            "LOD2": "name of a level of detail of the city model",
            "LOD3": "name of a level of detail of the city model",
            "CC0": "name of a licence",
            "360": "a 360-degree photograph: a kind, not a count",
            "3D": "three-dimensional",
        },
        "stretches": stretches,
        "sights": sights,
        "licence_families": licence_families,
        "licence_families_note": "review is 'unreviewed' until the licensing reviewer confirms a family for these files; "
                                 "change the word here and the picture changes with it.",
        "build_rows": build_rows,
        "build_rows_source": {"file": SOURCES["step1"], "field": step1_field,
                              "note": "the technical artist's findings of 28 December 2026; the counts were recomputed here"},
        "case": case,
        "case_note": "Every line under case is a judgement of the experience designer, an agent.",
        "text": text,
        "text_sources": {
            "map_between_2": {"file": SOURCES["route_edges"], "field": "edges[8..14].street and edges[17..23].street"},
            "map_corner": {"file": SOURCES["route_edges"], "field": "edges[4].street and edges[5].street"},
            "map_crossing": {"file": SOURCES["route_edges"], "field": "edges[30].street"},
            "set1_note": {"file": SOURCES["route_edges"], "field": "method_and_limits"},
            "set2_note": {"file": SOURCES["cc_photos"], "field": "method_and_limits: 'Read-only run on 19 Dec 2026', what 'Eye level' "
                          "and 'Night' mean; by_sight[].candidates[].eye_level and .night"},
            "set2_people": {"file": SOURCES["cc_photos"], "field": "method_and_limits: 'Several candidates show identifiable people: "
                            "visitors at the Nishiki portal, maiko, crowds' and the deeds' note on publicity and privacy rights"},
            "set2_night_A": {"file": SOURCES["cc_photos"], "field": "by_sight[sight=Nishiki Market west entrance].candidates[].night is false for all"},
            "build_note": {"file": SOURCES["step1"], "field": "without_capture; open_walking_video.finding; and "
                           + SOURCES["team"] + ", open questions table, row 8: 'Nobody can film in Kyoto for now'"},
            "photos_note_3": {"file": SOURCES["team"], "field": "open questions table, row 6: share-alike photographs"},
            "pace_note": {"file": SOURCES["benchmark"], "field": "table row Camera: 'walk 1.4 m/s'; the 1.0 m per second is the designer's judgement"},
            "build_both": {"file": SOURCES["step1"], "field": "without_capture: 'neither reaches a bar set by R1, R2 or R3 without a capture on foot'"},
            "case_default": {"file": SOURCES["team"], "field": "open questions table, row 1: 'Which stretch is next?'"},
            "sight_list_note": {"file": SOURCES["sight_facts"], "field": "sights[].facts[]; no review by the Kyoto editor is recorded"},
            "header_mini": "a caption for the small bars; they are drawn from the same numbers as the route line",
            "spelling": "The technical artist writes Naginata-hoko; the facts file writes Naginata-boko. The picture uses the facts file's spelling.",
        },
        "cross_checks": checks,
        "differences_from_technical_artist": differences,
        "not_checked": [
            "Nobody, person or agent, has looked at the picture or at any photograph counted here.",
            "No licence here has been confirmed by the licensing reviewer; each is as its source page shows it.",
            "The Wikimedia Commons files were counted, not viewed: nobody judged what they show or whether it is night. "
            "'Restaurant' is a match on the title only.",
            "Night in the Flickr set is the judgement of the agent that viewed those photographs on 19 December 2026.",
            "The sight notes have not been checked by the Kyoto editor.",
            "The Commons counts per stretch rest on a work record kept outside the repository; "
            "commons-files-by-stretch.json holds a copy of the rows used.",
            "The colour-vision figures use matrices typed from memory and not compared with their publication.",
            "The picture was opened only in a desktop browser build that imitates the phone, never on the phone itself.",
        ],
    }

    # 所有花括号编号都必须能在 numbers 里找到
    def placeholders(value):
        if isinstance(value, str):
            return re.findall(r"\{([A-Za-z0-9_.]+)\}", value)
        if isinstance(value, dict):
            return [name for item in value.values() for name in placeholders(item)]
        if isinstance(value, list):
            return [name for item in value for name in placeholders(item)]
        return []

    for name in placeholders([text, sights, build_rows, case]):
        require(name in numbers.rows, f"placeholder without a number: {name}")
    for sight in sights:
        require(sight["pos"] in numbers.rows, f"sight position without a number: {sight['pos']}")
    return document, extract


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if OUT_FILE.exists() and not args.overwrite:
        raise SystemExit(f"{OUT_FILE.name} exists; pass --overwrite to rebuild it from the sources")
    document, extract = build()
    OUT_FILE.write_text(json.dumps(document, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    EXTRACT_FILE.write_text(
        json.dumps({
            "what": "Wikimedia Commons files within 40 m of an edge midpoint of each stretch, one row per file.",
            "source": SOURCES["commons_work"],
            "licence_review": "unreviewed: licences are as Wikimedia Commons states them",
            "A": extract["A"],
            "B": extract["B"],
        }, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT_FILE.name}: {len(document['numbers'])} numbers, {len(document['cross_checks'])} cross-checks")
    print(f"wrote {EXTRACT_FILE.name}: {len(extract['A'])} files on A, {len(extract['B'])} files on B")
    for key in ("A.length_m", "A.time", "B.length_m", "B.time", "between.length_m", "B.first_sight_in_m", "B.sights_span_m",
                "A.hollow_length_m", "B.fine_length_m", "commons.A.total", "commons.B.total", "picked.A.total", "picked.B.total"):
        row = document["numbers"][key]
        print(f"  {key}: value {row['value']} shown {row['shown']!r}")


if __name__ == "__main__":
    main()

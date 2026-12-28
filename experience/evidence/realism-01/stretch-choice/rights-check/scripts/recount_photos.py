import collections
import html
import json
import math
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from PIL import Image

# 独立复算图上照片的数量、许可证归类和夜景标记；只读，不联网
REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
RAW_COMMONS = REPO / "artifacts/realism-01/decision-materials/round3/route-edges/work/commons_edges.json"
CC_PHOTOS = REPO / "experience/evidence/realism-01/decision-materials/round3/cc-photos.json"
PICTURE_DATA = REPO / "artifacts/realism-01/next-iteration/step2/stretch-choice.json"

STRETCHES = {"A": (1, 8), "B": (25, 54)}
PICKED_SIGHTS = {
    "A": ["Shijo-Karasuma crossing", "Mitsui frontage", "Nishiki Market west entrance"],
    "B": ["Takase River at Shijo", "Pontocho south entrance", "Shijo Bridge"],
}
# 四条河原町一带，用于太阳高度角
KYOTO_LAT, KYOTO_LON = 35.0037, 135.7697
JST = 9


def clean(text):
    return html.unescape(re.sub("<[^>]+>", "", text or "")).strip()


def family_from_code(code, short):
    # 以 Commons 的机器码为准，短名只作对照
    code = (code or "").lower()
    if code == "cc0":
        return "cc0pd"
    if code == "pd" or code.startswith("pd-"):
        return "cc0pd"
    if code.startswith("cc-by-sa-"):
        return "bysa"
    if code.startswith("cc-by-") and "-nc" not in code and "-nd" not in code:
        return "by"
    return f"other:{code}|{short}"


def family_from_flickr(label, url):
    # 以许可证链接为准
    url = (url or "").lower()
    if "/publicdomain/zero/" in url:
        return "cc0pd", "CC0 1.0"
    if "/publicdomain/mark/" in url:
        return "cc0pd", "Public Domain Mark 1.0"
    found = re.search(r"/licenses/(by(?:-sa)?)/(\d\.\d)", url)
    if found:
        return ("bysa" if found.group(1) == "by-sa" else "by"), f"CC {found.group(1).upper()} {found.group(2)}"
    return f"other:{label}|{url}", "unknown"


def sun_elevation(local, utc_offset_hours, latitude, longitude):
    # NOAA 太阳位置近似公式，返回高度角（度）
    utc = local - timedelta(hours=utc_offset_hours)
    day = (utc - datetime(2000, 1, 1, 12)).total_seconds() / 86400.0
    mean_longitude = math.radians((280.460 + 0.9856474 * day) % 360)
    mean_anomaly = math.radians((357.528 + 0.9856003 * day) % 360)
    ecliptic = mean_longitude + math.radians(1.915) * math.sin(mean_anomaly) + math.radians(0.020) * math.sin(2 * mean_anomaly)
    obliquity = math.radians(23.439 - 0.0000004 * day)
    right_ascension = math.atan2(math.cos(obliquity) * math.sin(ecliptic), math.cos(ecliptic))
    declination = math.asin(math.sin(obliquity) * math.sin(ecliptic))
    gmst_hours = (18.697374558 + 24.06570982441908 * day) % 24
    hour_angle = math.radians(gmst_hours * 15 + longitude) - right_ascension
    lat = math.radians(latitude)
    return math.degrees(math.asin(math.sin(lat) * math.sin(declination)
                                  + math.cos(lat) * math.cos(declination) * math.cos(hour_angle)))


def luminance_stats(path):
    with Image.open(path) as picture:
        pixels = np.asarray(picture.convert("RGB"), dtype=np.float64)
    luma = 0.2126 * pixels[..., 0] + 0.7152 * pixels[..., 1] + 0.0722 * pixels[..., 2]
    top = luma[: max(1, luma.shape[0] // 3)]
    return {"mean": round(float(luma.mean()), 1), "median": round(float(np.median(luma)), 1),
            "dark_share": round(float((luma < 50).mean()), 3), "top_third_mean": round(float(top.mean()), 1)}


def main():
    picture = json.loads(PICTURE_DATA.read_text(encoding="utf-8"))
    numbers = picture["numbers"]
    result = {"commons": {}, "flickr": {}, "compare_with_picture": []}

    # ---------- Wikimedia Commons：12 月 19 日的 API 原始回答 ----------
    raw = json.loads(RAW_COMMONS.read_text(encoding="utf-8"))
    pages = {}
    per_edge = {}
    for edge, answer in raw.items():
        ids = []
        for page in answer["pages"]:
            pages.setdefault(page["pageid"], {}).update(page)
            ids.append(page["pageid"])
        per_edge[int(edge)] = ids

    def row_of(pageid):
        page = pages[pageid]
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})

        def value(key):
            return clean(str(meta.get(key, {}).get("value", "")))

        return {
            "pageid": pageid,
            "title": page["title"],
            "short": value("LicenseShortName"),
            "code": value("License"),
            "usage": value("UsageTerms"),
            "attribution_required": value("AttributionRequired"),
            "artist": value("Artist")[:90],
            "credit": value("Credit")[:90],
            "uploader": info.get("user"),
            "uploaded": info.get("timestamp"),
            "taken": value("DateTimeOriginal")[:40],
            "categories": value("Categories").split("|") if value("Categories") else [],
            "has_coordinates": bool(page.get("coordinates")),
            "url": info.get("descriptionurl"),
        }

    commons_rows = {}
    for letter, (first, last) in STRETCHES.items():
        unique = {}
        raw_sum = 0
        for edge in range(first, last + 1):
            for pageid in per_edge[edge]:
                # 排名脚本丢掉了没有坐标的文件；这里照做并记下数量
                row = unique.get(pageid) or row_of(pageid)
                if not row["has_coordinates"]:
                    continue
                raw_sum += 1
                row.setdefault("edges", []).append(edge)
                unique[pageid] = row
        families = collections.Counter(family_from_code(row["code"], row["short"]) for row in unique.values())
        pairs = collections.Counter((row["short"], row["code"], row["usage"], row["attribution_required"]) for row in unique.values())
        restaurant = [row for row in unique.values() if "restaurant" in row["title"].lower()]
        uploaders = collections.Counter(row["uploader"] for row in unique.values() if family_from_code(row["code"], row["short"]) == "cc0pd")
        series = [row for row in unique.values() if re.search(r"N13P", row["title"])]
        series_categories = collections.Counter(category for row in series for category in row["categories"])
        hours = collections.Counter()
        for row in series:
            found = re.search(r"(\d{4})(am|pm)|\b(\d{2})(am|pm)\b", row["title"])
            if found:
                digits = found.group(1) or found.group(3)
                hours[int(digits[:2])] += 1
            else:
                hours["no time in title"] += 1
        other_pd = [row for row in unique.values() if row["code"].lower() != "cc0" and family_from_code(row["code"], row["short"]) == "cc0pd"]
        result["commons"][letter] = {
            "unique_files": len(unique),
            "per_edge_counts_add_up_to": raw_sum,
            "by_family": dict(families),
            "licence_strings": [{"short": key[0], "code": key[1], "usage_terms": key[2], "attribution_required": key[3], "files": count}
                                for key, count in pairs.most_common()],
            "titled_restaurant": len(restaurant),
            "titled_restaurant_all_cc0": all(row["code"].lower() == "cc0" for row in restaurant),
            "cc0pd_uploaders": uploaders.most_common(6),
            "series_N13P": {
                "files": len(series),
                "uploaders": collections.Counter(row["uploader"] for row in series).most_common(3),
                "licence_codes": collections.Counter(row["code"] for row in series).most_common(),
                "upload_dates": sorted({(row["uploaded"] or "")[:10] for row in series})[:12],
                "hour_in_title": {str(key): count for key, count in sorted(hours.items(), key=lambda item: str(item[0]))},
                "categories_most_common": series_categories.most_common(14),
            },
            "public_domain_not_cc0": [{key: row[key] for key in ("pageid", "title", "short", "code", "usage", "artist", "credit", "categories", "url")}
                                      for row in other_pd],
        }
        commons_rows[letter] = unique
        shown = {"total": numbers[f"commons.{letter}.total"]["value"], "cc0pd": numbers[f"commons.{letter}.cc0pd"]["value"],
                 "by": numbers[f"commons.{letter}.by"]["value"], "bysa": numbers[f"commons.{letter}.bysa"]["value"],
                 "restaurant": numbers[f"commons.{letter}.restaurant"]["value"]}
        mine = {"total": len(unique), "cc0pd": families.get("cc0pd", 0), "by": families.get("by", 0),
                "bysa": families.get("bysa", 0), "restaurant": len(restaurant)}
        for key in shown:
            result["compare_with_picture"].append({"what": f"Commons {letter} {key}", "picture_value": shown[key],
                                                   "recomputed": mine[key], "agree": shown[key] == mine[key]})

    # ---------- 抽样：每段按许可证字符串分层，固定种子 ----------
    chooser = random.Random(20261228)
    sample = []
    for letter, unique in commons_rows.items():
        groups = collections.defaultdict(list)
        for row in unique.values():
            groups[row["short"]].append(row)
        chosen = []
        for short, rows in sorted(groups.items()):
            rows = sorted(rows, key=lambda row: row["pageid"])
            take = 2 if short != "CC0" else 0
            chosen += chooser.sample(rows, min(take, len(rows)))
        cc0 = sorted(groups.get("CC0", []), key=lambda row: row["pageid"])
        series = [row for row in cc0 if "N13P" in row["title"]]
        others = [row for row in cc0 if "N13P" not in row["title"]]
        chosen += chooser.sample(others, min(4, len(others)))
        room = 25 - len(chosen)
        chosen += chooser.sample(series, min(room, len(series)))
        for row in chosen:
            sample.append({"stretch": letter, "pageid": row["pageid"], "title": row["title"], "recorded_short": row["short"],
                           "recorded_code": row["code"], "recorded_family": family_from_code(row["code"], row["short"]),
                           "uploader": row["uploader"], "edges": row["edges"], "url": row["url"]})
    result["commons"]["sample_for_the_source_check"] = sample

    # ---------- Flickr：景点处挑出的照片 ----------
    cc_photos = json.loads(CC_PHOTOS.read_text(encoding="utf-8"))
    by_sight = {entry["sight"]: entry["candidates"] for entry in cc_photos["by_sight"]}
    flickr_rows = {}
    for letter, sights in PICKED_SIGHTS.items():
        unique = {}
        night_by_sight = {}
        listed = 0
        for sight in sights:
            night_here = set()
            for candidate in by_sight[sight]:
                listed += 1
                entry = unique.setdefault(candidate["url"], dict(candidate, sights=[]))
                entry["sights"].append(sight)
                if candidate["night"]:
                    night_here.add(candidate["url"])
            night_by_sight[sight] = len(night_here)
        families = collections.Counter()
        nights = collections.Counter()
        exact = collections.Counter()
        checks = []
        for url, candidate in unique.items():
            family, exact_name = family_from_flickr(candidate["licence"], candidate["licence_url"])
            families[family] += 1
            exact[exact_name] += 1
            nights[family] += int(bool(candidate["night"]))
            taken = re.search(r"page data (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", candidate.get("date", ""))
            elevation = None
            if taken:
                elevation = round(sun_elevation(datetime.strptime(taken.group(1), "%Y-%m-%d %H:%M:%S"), JST, KYOTO_LAT, KYOTO_LON), 1)
            thumb = Path(candidate.get("saved_as", ""))
            stats = luminance_stats(thumb) if thumb.is_file() else None
            checks.append({"url": url, "sights": candidate["sights"], "licence": exact_name, "family": family,
                           "night_mark": bool(candidate["night"]), "taken": taken.group(1) if taken else None,
                           "sun_elevation_deg_if_clock_is_japan_time": elevation, "thumbnail": stats,
                           "author": candidate.get("author"), "title": candidate.get("title"),
                           "on_commons_already": candidate.get("on_commons_already")})
        flickr_rows[letter] = checks
        result["flickr"][letter] = {
            "rows_listed": listed, "unique_photographs": len(unique), "by_family": dict(families),
            "exact_licences": dict(exact), "night_total": sum(nights.values()), "night_by_family": dict(nights),
            "night_by_sight": night_by_sight,
        }
        shown = {"total": numbers[f"picked.{letter}.total"]["value"], "night": numbers[f"picked.{letter}.night"]["value"]}
        mine = {"total": len(unique), "night": sum(nights.values())}
        for family in ("cc0pd", "by", "bysa"):
            shown[family] = numbers[f"picked.{letter}.{family}"]["value"]
            mine[family] = families.get(family, 0)
            shown[family + "_night"] = numbers[f"picked.{letter}.{family}_night"]["value"]
            mine[family + "_night"] = nights.get(family, 0)
        for key in shown:
            result["compare_with_picture"].append({"what": f"Flickr {letter} {key}", "picture_value": shown[key],
                                                   "recomputed": mine[key], "agree": shown[key] == mine[key]})
    for key, sight in (("takase", "Takase River at Shijo"), ("pontocho", "Pontocho south entrance"), ("bridge", "Shijo Bridge")):
        shown = numbers[f"picked.B.night_{key}"]["value"]
        mine = result["flickr"]["B"]["night_by_sight"][sight]
        result["compare_with_picture"].append({"what": f"Flickr B night at {sight}", "picture_value": shown,
                                               "recomputed": mine, "agree": shown == mine})

    # ---------- 夜景标记：用拍摄时刻的太阳高度角和缩略图亮度对照 ----------
    night_check = {"rule": "sun elevation computed for Kyoto from the page's date-taken, read as Japan time; "
                           "thumbnail luminance on a 0 to 255 scale; a mark is questioned when the two numbers both point the other way",
                   "rows": [], "questioned": []}
    for letter, checks in flickr_rows.items():
        for row in checks:
            elevation, stats = row["sun_elevation_deg_if_clock_is_japan_time"], row["thumbnail"]
            sun_says_night = None if elevation is None else elevation < 0
            dark = None if stats is None else (stats["mean"] < 80 or stats["dark_share"] > 0.45)
            entry = {"stretch": letter, "url": row["url"], "sights": row["sights"], "night_mark": row["night_mark"],
                     "taken": row["taken"], "sun_elevation": elevation, "thumb_mean": None if stats is None else stats["mean"],
                     "thumb_dark_share": None if stats is None else stats["dark_share"],
                     "thumb_top_third_mean": None if stats is None else stats["top_third_mean"],
                     "sun_says_night": sun_says_night, "thumbnail_dark": dark}
            night_check["rows"].append(entry)
            if sun_says_night is not None and dark is not None and sun_says_night == dark and sun_says_night != row["night_mark"]:
                night_check["questioned"].append(entry)
    agree_sun = sum(1 for row in night_check["rows"] if row["sun_says_night"] is not None and row["sun_says_night"] == row["night_mark"])
    with_sun = sum(1 for row in night_check["rows"] if row["sun_says_night"] is not None)
    agree_dark = sum(1 for row in night_check["rows"] if row["thumbnail_dark"] is not None and row["thumbnail_dark"] == row["night_mark"])
    with_dark = sum(1 for row in night_check["rows"] if row["thumbnail_dark"] is not None)
    night_check["summary"] = {"photographs": len(night_check["rows"]), "with_a_time_taken": with_sun, "sun_agrees_with_mark": agree_sun,
                              "with_a_saved_thumbnail": with_dark, "thumbnail_agrees_with_mark": agree_dark,
                              "questioned_by_both": len(night_check["questioned"])}
    result["flickr"]["night_check"] = night_check

    # ---------- Flickr 抽样：公有领域的全部入选，其余分层随机 ----------
    flickr_sample = []
    for letter, checks in flickr_rows.items():
        rows = sorted(checks, key=lambda row: row["url"])
        forced = [row for row in rows if row["family"] == "cc0pd"]
        rest = [row for row in rows if row["family"] != "cc0pd"]
        groups = collections.defaultdict(list)
        for row in rest:
            groups[(row["licence"], row["night_mark"])].append(row)
        chosen = list(forced)
        order = sorted(groups)
        while len(chosen) < 7 and any(groups[key] for key in order):
            for key in order:
                if groups[key] and len(chosen) < 7:
                    chosen.append(groups[key].pop(chooser.randrange(len(groups[key]))))
        for row in chosen:
            flickr_sample.append({"stretch": letter, "url": row["url"], "recorded_licence": row["licence"], "recorded_family": row["family"],
                                  "night_mark": row["night_mark"], "sights": row["sights"], "author": row["author"], "title": row["title"]})
    result["flickr"]["sample_for_the_source_check"] = flickr_sample
    result["all_counts_agree"] = all(row["agree"] for row in result["compare_with_picture"])

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("all_counts_agree", result["all_counts_agree"])
    for row in result["compare_with_picture"]:
        if not row["agree"]:
            print("  DIFFERS", row)
    for letter in ("A", "B"):
        block = dict(result["commons"][letter])
        print("== commons", letter, json.dumps(block, ensure_ascii=False)[:3800])
    for letter in ("A", "B"):
        print("== flickr", letter, json.dumps(result["flickr"][letter], ensure_ascii=False))
    print("== night summary", json.dumps(night_check["summary"]))
    for row in night_check["questioned"]:
        print("  questioned", json.dumps(row, ensure_ascii=False))


if __name__ == "__main__":
    main()

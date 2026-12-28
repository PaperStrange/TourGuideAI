import html
import json
import re
import sys
from pathlib import Path

# 把今天 Commons API 的回答与 12 月 19 日的记录逐个文件对照
HERE = Path(sys.argv[1])
ANSWER = HERE / sys.argv[2] / "body"
OUT = HERE / "commons-sample-checked.json"


def clean(text):
    return html.unescape(re.sub("<[^>]+>", "", str(text or ""))).strip()


def family(code):
    code = (code or "").lower()
    if code == "cc0" or code == "pd" or code.startswith("pd-"):
        return "cc0pd"
    if code.startswith("cc-by-sa-"):
        return "bysa"
    if code.startswith("cc-by-") and "-nc" not in code and "-nd" not in code:
        return "by"
    return "outside the three families"


def main():
    asked = json.loads((HERE / "commons-combined-request.json").read_text(encoding="utf-8"))
    recorded = {row["pageid"]: row for row in json.loads((HERE / "photos-recounted.json").read_text(encoding="utf-8"))
                ["commons"]["sample_for_the_source_check"]}
    answer = json.loads(ANSWER.read_text(encoding="utf-8"))
    pages = answer["query"]["pages"]
    by_id = {page.get("pageid"): page for page in pages}
    rows = []
    for item in asked["files"]:
        page = by_id.get(item["pageid"])
        then = recorded[item["pageid"]]
        if page is None or "missing" in page:
            rows.append({"stretch": item["stretch"], "pageid": item["pageid"], "title": item["title"],
                         "found_today": False, "licence_recorded_19_dec": then["recorded_short"]})
            continue
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})

        def value(key):
            return clean(meta.get(key, {}).get("value", ""))

        categories = value("Categories").split("|") if value("Categories") else []
        rows.append({
            "stretch": item["stretch"],
            "pageid": item["pageid"],
            "title": page["title"],
            "url": info.get("descriptionurl"),
            "found_today": True,
            "licence_recorded_19_dec": then["recorded_short"],
            "licence_code_recorded": then["recorded_code"],
            "licence_today": value("LicenseShortName"),
            "licence_code_today": value("License"),
            "licence_url_today": value("LicenseUrl"),
            "usage_terms_today": value("UsageTerms"),
            "attribution_required_today": value("AttributionRequired"),
            "copyrighted_today": value("Copyrighted"),
            "restrictions_today": value("Restrictions"),
            "artist_today": value("Artist")[:100],
            "credit_today": value("Credit")[:100],
            "uploader": info.get("user"),
            "family_in_picture": then["recorded_family"],
            "family_today": family(value("License")),
            "licence_agrees": value("LicenseShortName") == then["recorded_short"] and value("License") == then["recorded_code"],
            "family_agrees": family(value("License")) == then["recorded_family"],
            "licence_review_categories": [c for c in categories if re.search(r"review|needing|missing permission|deletion|copyvio|no source|no license|flickr", c, re.I)],
            "title_changed": page["title"] != item["title"],
        })
    summary = {
        "asked": len(asked["files"]),
        "found_today": sum(1 for row in rows if row["found_today"]),
        "by_stretch": {letter: sum(1 for row in rows if row["stretch"] == letter) for letter in ("A", "B")},
        "licence_agrees": sum(1 for row in rows if row.get("licence_agrees")),
        "family_agrees": sum(1 for row in rows if row.get("family_agrees")),
        "by_licence_today": {},
        "with_restrictions_field": sum(1 for row in rows if row.get("restrictions_today")),
    }
    for row in rows:
        key = row.get("licence_today", "not found")
        summary["by_licence_today"][key] = summary["by_licence_today"].get(key, 0) + 1

    others = []
    for page in pages:
        if page.get("ns") == 14 or page["title"].lower().endswith(".webm"):
            entry = {"title": page["title"], "missing": "missing" in page, "pageid": page.get("pageid")}
            if "categoryinfo" in page:
                entry["categoryinfo"] = page["categoryinfo"]
            info = (page.get("imageinfo") or [{}])[0]
            if info:
                meta = info.get("extmetadata", {})
                entry.update({
                    "url": info.get("descriptionurl"), "uploader": info.get("user"), "uploaded": info.get("timestamp"),
                    "mime": info.get("mime"), "bytes": info.get("size"), "width": info.get("width"), "height": info.get("height"),
                    "duration_s": info.get("duration"),
                    "licence": clean(meta.get("LicenseShortName", {}).get("value", "")),
                    "licence_code": clean(meta.get("License", {}).get("value", "")),
                    "licence_url": clean(meta.get("LicenseUrl", {}).get("value", "")),
                    "usage_terms": clean(meta.get("UsageTerms", {}).get("value", "")),
                    "attribution_required": clean(meta.get("AttributionRequired", {}).get("value", "")),
                    "artist": clean(meta.get("Artist", {}).get("value", ""))[:120],
                    "credit": clean(meta.get("Credit", {}).get("value", ""))[:120],
                    "taken": clean(meta.get("DateTimeOriginal", {}).get("value", ""))[:60],
                    "categories": clean(meta.get("Categories", {}).get("value", "")).split("|"),
                })
            others.append(entry)
    normalized = answer["query"].get("normalized", [])
    OUT.write_text(json.dumps({"summary": summary, "rows": rows, "category_and_video": others, "normalized": normalized},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    for row in rows:
        if not row.get("licence_agrees") or row.get("licence_review_categories") or row.get("restrictions_today"):
            print("  NOTE", json.dumps({key: row.get(key) for key in ("stretch", "pageid", "title", "found_today", "licence_recorded_19_dec",
                                                                    "licence_today", "licence_review_categories", "restrictions_today")},
                                       ensure_ascii=False)[:420])
    for entry in others:
        print("  OTHER", json.dumps(entry, ensure_ascii=False)[:1100])


if __name__ == "__main__":
    main()

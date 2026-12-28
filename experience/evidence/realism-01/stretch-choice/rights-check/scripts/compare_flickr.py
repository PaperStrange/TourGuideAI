import json
import re
import sys
from pathlib import Path

# 把今天 Flickr oEmbed 的回答与 12 月 19 日记录的许可证逐张对照
HERE = Path(sys.argv[1])
REPO = Path(sys.argv[2])
OUT = HERE / "flickr-sample-checked.json"
CC_PHOTOS = REPO / "experience/evidence/realism-01/decision-materials/round3/cc-photos.json"
PICKED = {
    "A": ["Shijo-Karasuma crossing", "Mitsui frontage", "Nishiki Market west entrance"],
    "B": ["Takase River at Shijo", "Pontocho south entrance", "Shijo Bridge"],
}
# Flickr 的许可证编号
FLICKR_IDS = {
    "0": "All Rights Reserved", "1": "CC BY-NC-SA 2.0", "2": "CC BY-NC 2.0", "3": "CC BY-NC-ND 2.0", "4": "CC BY 2.0",
    "5": "CC BY-SA 2.0", "6": "CC BY-ND 2.0", "7": "No known copyright restrictions", "8": "United States Government Work",
    "9": "CC0 1.0", "10": "Public Domain Mark 1.0", "11": "CC BY 4.0", "12": "CC BY-SA 4.0", "13": "CC BY-ND 4.0",
    "14": "CC BY-NC 4.0", "15": "CC BY-NC-SA 4.0", "16": "CC BY-NC-ND 4.0",
}


def family(url):
    url = (url or "").lower()
    if "/publicdomain/zero/" in url:
        return "cc0pd", "CC0 1.0"
    if "/publicdomain/mark/" in url:
        return "cc0pd", "Public Domain Mark 1.0"
    found = re.search(r"/licenses/(by(?:-nc)?(?:-nd)?(?:-sa)?)/(\d\.\d)", url)
    if found:
        code = found.group(1)
        name = f"CC {code.upper()} {found.group(2)}"
        if code == "by":
            return "by", name
        if code == "by-sa":
            return "bysa", name
        return "outside the three families", name
    return "outside the three families", "unknown"


def main():
    ledger = [json.loads(line) for line in (HERE / "web-log.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    recorded = {}
    photos = json.loads(CC_PHOTOS.read_text(encoding="utf-8"))
    for entry in photos["by_sight"]:
        for letter, sights in PICKED.items():
            if entry["sight"] in sights:
                for candidate in entry["candidates"]:
                    row = recorded.setdefault(candidate["url"], dict(candidate, stretch=letter, sights=[]))
                    row["sights"].append(entry["sight"])
    rows = []
    for request in ledger:
        if not request["saved"].split("/")[-1].split("-", 1)[1].startswith("flickr-oembed-"):
            continue
        body = json.loads((HERE / request["saved"] / "body").read_text(encoding="utf-8"))
        page = body["web_page"]
        then = recorded[page]
        family_then, name_then = family(then["licence_url"])
        family_now, name_now = family(body.get("license_url"))
        rows.append({
            "request": request["n"],
            "read_utc": request["time_utc"],
            "stretch": then["stretch"],
            "sights": then["sights"],
            "url": page,
            "title_today": body.get("title"),
            "author_today": body.get("author_name"),
            "author_recorded": then["author"],
            "licence_recorded_19_dec": name_then,
            "licence_today": name_now,
            "flickr_licence_words_today": body.get("license"),
            "flickr_licence_id_today": body.get("license_id"),
            "flickr_licence_id_means": FLICKR_IDS.get(str(body.get("license_id"))),
            "licence_url_today": body.get("license_url"),
            "family_in_picture": family_then,
            "family_today": family_now,
            "licence_agrees": name_then == name_now and FLICKR_IDS.get(str(body.get("license_id"))) == name_now,
            "family_agrees": family_then == family_now,
            "night_mark": bool(then["night"]),
            "date_recorded": then["date"],
        })
    summary = {
        "photographs": len(rows),
        "by_stretch": {letter: sum(1 for row in rows if row["stretch"] == letter) for letter in ("A", "B")},
        "licence_agrees": sum(1 for row in rows if row["licence_agrees"]),
        "family_agrees": sum(1 for row in rows if row["family_agrees"]),
        "by_licence_today": {},
    }
    for row in rows:
        summary["by_licence_today"][row["licence_today"]] = summary["by_licence_today"].get(row["licence_today"], 0) + 1
    OUT.write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    for row in rows:
        print(row["request"], row["stretch"], row["url"].replace("https://www.flickr.com/photos/", "").ljust(34),
              row["licence_recorded_19_dec"].ljust(23), "->", str(row["licence_today"]).ljust(23), "id", row["flickr_licence_id_today"],
              "OK" if row["licence_agrees"] else "DIFFERS", "| night" if row["night_mark"] else "| day", "|", row["author_today"], "|", (row["title_today"] or "")[:50])


if __name__ == "__main__":
    main()

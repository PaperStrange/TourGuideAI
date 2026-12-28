import glob
import json
import re
import sys
from pathlib import Path

# 核对：结果文件里引用的每一句条款，都必须能在今天保存的原文里逐字找到
HERE = Path(__file__).resolve().parent
QUOTES_FILE = Path(sys.argv[1])
OUT_FILE = Path(sys.argv[2])


def squeeze(text):
    # 只归一化空白和几种引号，不改动任何词
    text = text.replace("\u00a0", " ")
    for curly, plain in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')):
        text = text.replace(curly, plain)
    return re.sub(r"\s+", " ", text).strip()


def source_text(pattern):
    paths = sorted(glob.glob(str(HERE / pattern)))
    if not paths:
        return None, None
    path = Path(paths[0])
    return path, squeeze(path.read_text(encoding="utf-8", errors="replace"))


def main():
    wanted = json.loads(QUOTES_FILE.read_text(encoding="utf-8"))
    rows = []
    for entry in wanted:
        path, text = source_text(entry["source"])
        for quote in entry["quotes"]:
            # 引文里的省略号把一句话分成几段，每一段都要找到
            parts = [squeeze(part) for part in re.split(r"\s*(?:\.\.\.|…)\s*", quote) if squeeze(part)]
            found = text is not None and all(part in text for part in parts)
            rows.append({
                "source": entry["source"],
                "file": None if path is None else str(path.relative_to(HERE)),
                "quote": quote,
                "found_word_for_word": bool(found),
                "missing_parts": [] if found or text is None else [part for part in parts if part not in text],
            })
    result = {
        "what": "Each clause quoted in check.json, searched word for word in the copy saved on 28 December 2026. "
                "Only white space and curly quotation marks are normalised.",
        "quotes": len(rows),
        "found": sum(1 for row in rows if row["found_word_for_word"]),
        "rows": rows,
    }
    OUT_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{result['found']} of {result['quotes']} quotes found word for word")
    for row in rows:
        if not row["found_word_for_word"]:
            print("  MISSING:", row["source"], "|", json.dumps(row["missing_parts"], ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()

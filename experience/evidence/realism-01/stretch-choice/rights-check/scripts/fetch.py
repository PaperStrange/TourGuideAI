import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# 每个外部请求都经过这里：记账、存原文、超过上限就拒绝
HERE = Path(__file__).resolve().parent
LEDGER = HERE / "web-log.jsonl"
RAW = HERE / "raw"
BUDGET = 45
AGENT = "licence-terms-check/1.0 (read-only script; one request per page)"


def used_so_far():
    if not LEDGER.is_file():
        return 0, 0
    rows = [json.loads(line) for line in LEDGER.read_text(encoding="utf-8").splitlines() if line.strip()]
    return sum(row["counted"] for row in rows), len(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("url")
    parser.add_argument("--purpose", required=True)
    parser.add_argument("--post", action="append", default=[], help="key=value, sent url-encoded in the body")
    parser.add_argument("--accept", default=None)
    parser.add_argument("--agent", default=AGENT)
    parser.add_argument("--no-follow", action="store_true")
    args = parser.parse_args()

    used, rows = used_so_far()
    if used + 1 > BUDGET:
        sys.exit(f"budget of {BUDGET} requests is used up ({used}); not sent")

    folder = RAW / f"{rows + 1:02d}-{args.name}"
    folder.mkdir(parents=True, exist_ok=False)
    body, headers = folder / "body", folder / "headers.txt"
    command = ["curl", "-sS", "--max-time", "90", "--compressed", "-A", args.agent,
               "-D", str(headers), "-o", str(body), "-w", "%{json}"]
    if not args.no_follow:
        command += ["-L", "--max-redirs", "3"]
    if args.accept:
        command += ["-H", f"Accept: {args.accept}"]
    for pair in args.post:
        command += ["--data-urlencode", pair]
    command.append(args.url)
    done = subprocess.run(command, capture_output=True, text=True)
    facts = {}
    if done.stdout.strip():
        try:
            facts = json.loads(done.stdout)
        except json.JSONDecodeError:
            facts = {}
    redirects = int(facts.get("num_redirects") or 0)
    row = {
        "n": rows + 1,
        "counted": 1 + redirects,
        "used_after": used + 1 + redirects,
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "POST" if args.post else "GET",
        "url": args.url,
        "final_url": facts.get("url_effective"),
        "status": facts.get("response_code"),
        "redirects_followed": redirects,
        "bytes": facts.get("size_download"),
        "content_type": facts.get("content_type"),
        "curl_exit": done.returncode,
        "curl_error": done.stderr.strip()[:300],
        "saved": str(folder.relative_to(HERE)),
        "purpose": args.purpose,
    }
    with LEDGER.open("a", encoding="utf-8") as ledger:
        ledger.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({key: row[key] for key in ("n", "used_after", "status", "bytes", "content_type", "final_url", "curl_exit", "curl_error", "saved")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

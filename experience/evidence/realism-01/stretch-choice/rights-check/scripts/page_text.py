import html
import re
import sys
from pathlib import Path

# 把存下的网页转成纯文本，按关键词打印带行号的片段；只读
folder = Path(sys.argv[1])
patterns = sys.argv[2:]
raw = (folder / "body").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
text = re.sub(r"<br\s*/?>|</p>|</h\d>|</li>|</div>|</tr>|</dd>|</dt>", "\n", text, flags=re.I)
text = html.unescape(re.sub(r"<[^>]+>", "", text))
text = re.sub(r"[ \t\r\u3000]+", " ", text)
lines = [line.strip() for line in text.split("\n") if line.strip()]
(folder / "text.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
title = re.findall(r"<title[^>]*>(.*?)</title>", raw, flags=re.S | re.I)
print("title:", [item.strip()[:120] for item in title[:1]], "| lines:", len(lines), "| chars:", sum(len(line) for line in lines))
limit = 420
for pattern in patterns:
    shown = 0
    for number, line in enumerate(lines):
        found = re.search(pattern, line, flags=re.I)
        if found and shown < 6:
            start = max(0, found.start() - 160)
            print(f"[{number}] /{pattern}/ {line[start:start + limit]}")
            shown += 1
    if not shown:
        print(f"/{pattern}/ not found")

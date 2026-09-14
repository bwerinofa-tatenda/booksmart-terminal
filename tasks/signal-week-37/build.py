"""Build the week page by putting the title and the data into the template."""

import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template.html"
TOKENS = ("__PAGE_TITLE__", "__WEEK_DATA__")


def payload(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: python build.py DATA_JSON OUT_HTML")
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    page = TEMPLATE.read_text(encoding="utf-8")
    for token in TOKENS:
        if page.count(token) != 1:
            print(f"build: template must hold {token} exactly once, found {page.count(token)}")
            return 1
    page = page.replace("__PAGE_TITLE__", html.escape(data["meta"]["title"]))
    page = page.replace("__WEEK_DATA__", payload(data))
    out = Path(sys.argv[2])
    out.write_text(page, encoding="utf-8", newline="\n")
    print(f"build: wrote {out} ({len(page.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Build project/report.html from project/report_src.html.

Every <img src="figures/NAME.png"> in the source template is replaced by a
base64 data URI, so the resulting HTML is a single self-contained file.
Usage:  python 11_build_report_html.py
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "project", "report_src.html")
OUT = os.path.join(ROOT, "project", "report.html")
FIG = os.path.join(ROOT, "project", "figures")

IMG_RE = re.compile(r'src="figures/([^"]+\.png)"')


def main():
    html = open(SRC, encoding="utf-8").read()

    def repl(m):
        name = m.group(1)
        path = os.path.join(FIG, name)
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        b64 = base64.b64encode(open(path, "rb").read()).decode("ascii")
        print(f"  inlined {name}: {len(b64) // 1024} KB base64")
        return 'src="data:image/png;base64,' + b64 + '"'

    html = IMG_RE.sub(repl, html)
    assert 'src="figures/' not in html, "unresolved figure reference"
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"wrote {OUT}  ({os.path.getsize(OUT) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()

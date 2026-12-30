"""Embed the results and the font in the self-contained HTML dashboard."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "src/dashboard_template.html").read_text()
parts = {"/*DATA*/null": (ROOT / "outputs/dashboard_data.json").read_text(),
         "/*F2*/": base64.b64encode((ROOT / "src/fonts/plex-400.woff2").read_bytes()).decode(),
         "/*F3*/": base64.b64encode((ROOT / "src/fonts/plex-600.woff2").read_bytes()).decode()}
for mark, value in parts.items():
    assert html.count(mark) == 1, mark
    html = html.replace(mark, value)
(ROOT.parent / "web/index.html").write_text(html)
print("../web/index.html written")

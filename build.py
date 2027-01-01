"""Makes the light online version in _site/: pictures and fonts leave the one big HTML file and load only when needed.

Usage: python3 build.py
"""
import base64
import hashlib
import re
import shutil
from pathlib import Path

SOURCE = Path("its-my-story-website-and-app.html")
SITE = Path("_site")
ENDINGS = {"image/webp": "webp", "image/svg+xml": "svg", "font/woff2": "woff2"}

shutil.rmtree(SITE, ignore_errors=True)
(SITE / "files").mkdir(parents=True)


def move_out(found):
    data = base64.b64decode(found[2], validate=True)
    name = f"files/{hashlib.sha256(data).hexdigest()[:20]}.{ENDINGS[found[1]]}"
    (SITE / name).write_bytes(data)
    return name


page, moved = re.subn(r"data:([a-z]+/[a-z0-9+]+);base64,([A-Za-z0-9+/=]+)", move_out, SOURCE.read_text("utf-8"))
(SITE / "index.html").write_text(page, "utf-8")

# A broken or half-copied source file must stop the deployment.
assert page.rstrip().endswith("</html>") and 'id="data"' in page, "the HTML file is not complete"
assert moved > 300 and ";base64," not in page, "pictures were not moved out"
print(f"{moved} pictures and fonts moved out, page is {len(page.encode()) / 1e6:.1f} MB")

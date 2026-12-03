"""Build the optional WP adapter from the reviewed static homepage. No deployment."""
from pathlib import Path
import re
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "zapowiedz"
PLUGIN = ROOT / "wordpress" / "zsp6-zapowiedz"
html = (SOURCE / "index.html").read_text(encoding="utf-8")
body = re.search(r"<body\b[^>]*>(.*?)</body>", html, re.S | re.I)
if not body or 'id="zsp6-home"' not in body[1] or 'id="main"' not in body[1]:
    raise SystemExit("Missing homepage wrapper or main landmark; package not generated.")
fragment = body[1].strip().replace('src="assets/', 'src="zsp6-home/assets/')
if "<script" in fragment.lower():
    raise SystemExit("Review scripts before changing the static-only packaging contract.")
if "<?" in fragment:
    raise SystemExit("PHP tags are forbidden in the static source fragment.")
guard = "<?php\nif ( ! defined( 'ABSPATH' ) ) { exit; }\n?>\n"
(PLUGIN / "content.php").write_text(guard + fragment + "\n", encoding="utf-8")
(PLUGIN / "content.html").unlink(missing_ok=True)
(PLUGIN / "assets").mkdir(exist_ok=True)
for name in ("zapowiedz.css", "logo.webp", "ankieta.js"):
    shutil.copyfile(SOURCE / "assets" / name, PLUGIN / "assets" / name)
output = ROOT / "dist"
output.mkdir(exist_ok=True)
archive = output / "zsp6-zapowiedz.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as package:
    for name in ("zsp6-zapowiedz.php", "template.php", "content.php", "README.md",
                 "assets/zapowiedz.css", "assets/logo.webp", "assets/ankieta.js"):
        file = PLUGIN / name
        package.write(file, file.relative_to(PLUGIN.parent))
print(f"Prepared {archive}; not installed or deployed.")


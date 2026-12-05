"""Prepare an executable distribution with license material and SHA-256."""
import hashlib
import importlib.metadata as metadata
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "release" / "LocalAI-Doctor-windows-x64"
STAGE.mkdir(parents=True, exist_ok=False)
exe = STAGE / "LocalAI-Doctor.exe"
shutil.copy2(ROOT / "dist" / exe.name, exe)
shutil.copy2(ROOT / "LICENSE", STAGE / "LICENSE")
shutil.copy2(ROOT / "docs" / "windows.md", STAGE / "START-HERE.md")
notices = STAGE / "third-party"
notices.mkdir()
# Retain installed distribution metadata and license/notice files. Include
# build dependencies as well so the bundle carries their notices.
for dist in metadata.distributions():
    name = dist.metadata.get("Name", "unknown")
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
    target = notices / safe
    target.mkdir(exist_ok=True)
    # Preserve original metadata without reserializing parsed email headers.
    raw = dist.read_text("METADATA") or dist.read_text("PKG-INFO")
    if raw is not None:
        (target / "METADATA.txt").write_text(raw, encoding="utf-8")
    else:
        (target / "METADATA.txt").write_text(f"Name: {name}\nVersion: {dist.version}\n", encoding="utf-8")
    for path in dist.files or ():
        name_lower = path.name.lower()
        if not (name_lower.startswith(("license", "licence", "copying", "notice")) or "licenses" in path.parts):
            continue
        source = Path(dist.locate_file(path))
        if source.is_file():
            filename = "_".join(part for part in path.parts if part not in (".", ".."))
            shutil.copy2(source, target / filename)
python_license = Path(sys.base_prefix) / "LICENSE.txt"
if python_license.is_file():
    shutil.copy2(python_license, notices / "Python-LICENSE.txt")
(STAGE / "SHA256SUMS.txt").write_text(hashlib.sha256(exe.read_bytes()).hexdigest() + "  " + exe.name + "\n", encoding="ascii")

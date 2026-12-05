"""Best-effort GPU inventory; unknown memory stays unknown."""
from dxgi import windows_adapters
import csv
import json
import platform
import re
import shutil
import subprocess
from pathlib import Path


def run_probe(args):
    if not shutil.which(args[0]):
        return None
    try:
        result = subprocess.run(args, capture_output=True, text=True,
                                errors="replace", timeout=5, check=True)
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        return None


def gpu(name, vram_mib, source):
    return {"name": name, "vram_mib": vram_mib, "source": source}


def parse_nvidia(output):
    cards = []
    for row in csv.reader((output or "").splitlines()):
        if len(row) != 2 or not row[0].strip():
            continue
        try:
            memory = int(row[1].strip())
            if memory <= 0:
                memory = None
        except ValueError:
            memory = None
        cards.append(gpu(row[0].strip(), memory, "nvidia-smi"))
    return cards


def detect_gpus(system=None, run=run_probe, drm_root=Path("/sys/class/drm"), dxgi_probe=windows_adapters):
    system = system or platform.system()
    if system == 'Windows':
        dxgi_cards = dxgi_probe()
        if dxgi_cards:
            return dxgi_cards
    cards = parse_nvidia(run(["nvidia-smi", "--query-gpu=name,memory.total",
                              "--format=csv,noheader,nounits"]))
    if system == "Windows":
        output = run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                      "Get-CimInstance Win32_VideoController | Select-Object Name | ConvertTo-Json -Compress"])
        try:
            entries = json.loads(output or "[]")
            if isinstance(entries, dict):
                entries = [entries]
            if isinstance(entries, list):
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    name = entry.get("Name")
                    if isinstance(name, str) and not any(c["name"].casefold() == name.casefold() for c in cards):
                        cards.append(gpu(name, None, "Windows CIM"))
        except ValueError:
            pass
    elif system == "Linux":
        for path in sorted(drm_root.glob("card*")):
            if not re.fullmatch(r"card\d+", path.name):
                continue
            try:
                vendor = (path / "device/vendor").read_text().strip().lower()
            except OSError:
                continue
            if vendor == "0x10de" and any(c["source"] == "nvidia-smi" for c in cards):
                continue
            name = {"0x1002": "AMD", "0x8086": "Intel", "0x10de": "NVIDIA"}.get(vendor, "Unknown vendor")
            memory = None
            try:
                value = int((path / "device/mem_info_vram_total").read_text())
                if value > 0:
                    memory = value // 1024**2
            except (OSError, ValueError):
                pass
            cards.append(gpu(f"{name} ({path.name})", memory, "Linux DRM"))
    elif system == "Darwin":
        output = run(["system_profiler", "SPDisplaysDataType", "-json"])
        try:
            data = json.loads(output or "{}")
            entries = data.get("SPDisplaysDataType", []) if isinstance(data, dict) else []
            if isinstance(entries, list):
                for entry in entries:
                    if isinstance(entry, dict):
                        name = entry.get("sppci_model") or entry.get("_name")
                        if isinstance(name, str):
                            cards.append(gpu(name, None, "macOS system_profiler"))
        except ValueError:
            pass
    return cards


def model_tier(available_gib):
    """Conservative CPU/RAM starting points, not a compatibility test."""
    if available_gib < 4:
        return "insufficient_headroom"
    if available_gib < 8:
        return "1-3B"
    if available_gib < 16:
        return "3-7B"
    return "7-13B"

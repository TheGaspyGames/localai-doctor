"""Read-only diagnostics for a local Ollama environment."""
import json
import platform
import shutil
import sys
from hardware import detect_gpus, model_tier
from display import render_report
from urllib import request, error

import psutil

BASE = "http://127.0.0.1:11434"
VERSION = "0.2.0"


def query(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = request.Request(BASE + path, data=data,
                          headers={"Content-Type": "application/json"})
    # Ignore proxy environment variables and reject redirects to other hosts.
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = request.build_opener(request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=3) as response:
        result = json.loads(response.read(2_000_001))
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result


def diagnose(fetch=query, gpu_probe=detect_gpus):
    ram = psutil.virtual_memory()
    report = {
        "os": platform.system(),
        "python": platform.python_version(),
        "ram_total_gib": round(ram.total / 1024**3, 2),
        "ram_available_gib": round(ram.available / 1024**3, 2),
        "ollama_on_path": shutil.which("ollama") is not None,
        "ollama_reachable": False,
        "models": [],
        "notes": [],
    }
    report["gpus"] = gpu_probe()
    report["model_tier"] = model_tier(report["ram_available_gib"])
    try:
        models = fetch("/api/tags").get("models")
        if not isinstance(models, list):
            raise ValueError("Unexpected model list")
        report["ollama_reachable"] = True
    except (OSError, ValueError, TypeError):
        report["notes"].append("ollama_unavailable")
        return report
    for entry in models[:50]:
        if not isinstance(entry, dict):
            continue
        name = entry.get("name") or entry.get("model")
        if not isinstance(name, str):
            continue
        model = {"name": name, "capabilities": None}
        try:
            caps = fetch("/api/show", {"model": name}).get("capabilities")
            if isinstance(caps, list):
                model["capabilities"] = [c for c in caps if isinstance(c, str)]
        except (OSError, ValueError, TypeError):
            pass
        report["models"].append(model)
    if len(models) > 50:
        report["notes"].append("model_limit")
    if not models:
        report["notes"].append("no_models")
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--lang", choices=["en", "es"], default="en")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument("--export", metavar="PATH", help="Save JSON to a new local file")
    args = parser.parse_args()
    report = diagnose()
    encoded = json.dumps(report, indent=2, ensure_ascii=True)
    if args.export:
        try:
            with open(args.export, "x", encoding="utf-8") as file:
                file.write(encoded + "\n")
        except OSError as exc:
            parser.error(f"Cannot create report: {exc}")
    if args.json:
        print(encoded)
    else:
        render_report(report, args.lang)


if __name__ == "__main__":
    main()

"""Read-only diagnostics for a local Ollama environment."""
import json
import platform
import shutil
import sys
from urllib import request, error

import psutil

BASE = "http://127.0.0.1:11434"
VERSION = "0.1.0"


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


def diagnose(fetch=query):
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
    try:
        models = fetch("/api/tags").get("models")
        if not isinstance(models, list):
            raise ValueError("Unexpected model list")
        report["ollama_reachable"] = True
    except (OSError, ValueError, TypeError):
        report["notes"].append("Ollama service unavailable or returned invalid data. Check that Ollama is running locally.")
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
        report["notes"].append("Only the first 50 model entries were inspected.")
    if not models:
        report["notes"].append("No installed models reported.")
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.parse_args()
    print(json.dumps(diagnose(), indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

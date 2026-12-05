"""Read-only diagnostics for local AI environments."""
import json
import platform
import shutil
from privacy import share_safe
from pathlib import Path
from integrations import check_local_api, check_mcp_file
from hardware import detect_gpus, model_tier
from intelligence import cpu_info, model_estimates, readiness
from display import render_report
from urllib import request, error

import psutil

BASE = "http://127.0.0.1:11434"
VERSION = "0.5.0"


def query(path, payload=None, base=BASE):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = request.Request(base + path, data=data,
                          headers={"Content-Type": "application/json"})
    # Ignore proxy environment variables and reject redirects to other hosts.
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = request.build_opener(request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=3) as response:
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Response exceeds size limit")
        result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result


def diagnose(fetch=query, gpu_probe=detect_gpus, api_probe=None, mcp_path=None, cpu_probe=cpu_info, bits=4):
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
    report["version"] = VERSION
    report["schema_version"] = 2
    try:
        free = shutil.disk_usage(Path.cwd()).free
        report["working_volume_free_gib"] = round(free / 1024**3, 2)
    except OSError:
        report["working_volume_free_gib"] = None
    report["gpus"] = gpu_probe()
    report["cpu"] = cpu_probe()
    report["model_estimates"] = model_estimates(report["ram_available_gib"], bits)
    report["readiness"] = readiness(report["ram_available_gib"])
    if api_probe is not None:
        report["local_api"] = api_probe()
    if mcp_path is not None:
        report["mcp"] = check_mcp_file(mcp_path)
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
    parser.add_argument("--lm-studio", action="store_true", help="Check local OpenAI-compatible API on port 1234")
    parser.add_argument("--mcp-config", metavar="PATH", help="Inspect an MCP JSON file without executing servers")
    parser.add_argument('--bits', type=int, choices=[4, 8, 16], default=4, help='Nominal weight precision for estimates')
    parser.add_argument("--share-safe", action="store_true", help="Remove CPU/GPU names and installed model identifiers; JSON only")
    args = parser.parse_args()
    if args.share_safe and not (args.json or args.export):
        parser.error("--share-safe requires --json or --export")
    probe = (lambda: check_local_api(lambda: query("/v1/models", base="http://127.0.0.1:1234"))) if args.lm_studio else None
    report = diagnose(api_probe=probe, mcp_path=args.mcp_config, bits=args.bits)
    encoded = json.dumps(share_safe(report) if args.share_safe else report, indent=2, ensure_ascii=True)
    if args.export:
        try:
            with open(args.export, "x", encoding="utf-8") as file:
                file.write(encoded + "\n")
        except OSError as exc:
            parser.error(f"Cannot create report: {exc}")
    if args.json:
        print(encoded)
    elif not args.share_safe:
        render_report(report, args.lang)


if __name__ == "__main__":
    main()

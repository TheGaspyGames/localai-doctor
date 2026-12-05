"""Read-only local API and opt-in MCP configuration checks."""
import json
from urllib.error import HTTPError
from urllib.parse import urlsplit


def check_local_api(fetch):
    result = {"status": "unavailable", "models": []}
    try:
        data = fetch()
    except HTTPError as exc:
        if exc.code in (401, 403):
            result["status"] = "auth_required"
        return result
    except OSError:
        return result
    except (ValueError, TypeError):
        result["status"] = "invalid_response"
        return result
    if not isinstance(data, dict) or not isinstance(data.get("data"), list):
        result["status"] = "invalid_response"
        return result
    result["status"] = "reachable"
    result["models"] = [entry["id"] for entry in data["data"][:50]
                        if isinstance(entry, dict) and isinstance(entry.get("id"), str)]
    return result


def valid_url(value):
    if not isinstance(value, str):
        return False
    try:
        parts = urlsplit(value)
        return parts.scheme in ("http", "https") and bool(parts.hostname) and parts.port != 0
    except ValueError:
        return False


def validate_mcp(data):
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
        return {"status": "invalid_root", "servers": []}
    servers = []
    for index, entry in enumerate(data["mcpServers"].values(), 1):
        issues = []
        if not isinstance(entry, dict):
            issues.append("entry")
        else:
            if ("command" in entry) == ("url" in entry):
                issues.append("transport")
            if "command" in entry and (not isinstance(entry["command"], str) or not entry["command"].strip()):
                issues.append("command")
            if "url" in entry and not valid_url(entry["url"]):
                issues.append("url")
            if "args" in entry and (not isinstance(entry["args"], list) or not all(isinstance(a, str) for a in entry["args"])):
                issues.append("args")
            for field in ("env", "headers"):
                if field in entry:
                    value = entry[field]
                    if not isinstance(value, dict) or not all(isinstance(v, str) for v in value.values()):
                        issues.append(field)
        # Never include names, paths, commands, arguments, URLs or credentials.
        servers.append({"index": index, "issues": issues})
    return {"status": "checked", "servers": servers}


def check_mcp_file(path):
    try:
        with open(path, "rb") as stream:
            raw = stream.read(1_000_001)
    except OSError:
        return {"status": "unreadable", "servers": []}
    if len(raw) > 1_000_000:
        return {"status": "too_large", "servers": []}
    try:
        return validate_mcp(json.loads(raw))
    except (ValueError, RecursionError):
        return {"status": "invalid_json", "servers": []}

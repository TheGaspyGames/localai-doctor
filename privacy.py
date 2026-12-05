"""Minimize report details before sharing. This is not anonymization."""
from copy import deepcopy


def share_safe(report):
    result = deepcopy(report)
    result["models"] = [{"capabilities": model["capabilities"]}
                        for model in result.get("models", [])]
    if "local_api" in result:
        api = result["local_api"]
        api["model_count_reported"] = len(api.get("models", []))
        api["models"] = []
    if "cpu" in result:
        result["cpu"]["name"] = None
    for card in result.get("gpus", []):
        card["name"] = "Redacted"
    result["share_safe"] = True
    return result

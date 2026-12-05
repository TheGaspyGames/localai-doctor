"""Hardware information and illustrative memory budgets."""
import math
import platform
import sys
import ctypes
from pathlib import Path
import psutil

CATALOG = (
    ("Qwen2.5-0.5B-Instruct", 0.49, "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF"),
    ("Qwen2.5-1.5B-Instruct", 1.54, "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct"),
    ("Qwen2.5-3B-Instruct", 3.09, "https://huggingface.co/Qwen/Qwen2.5-3B-Instruct"),
    ("Qwen2.5-7B-Instruct", 7.61, "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct"),
    ("Qwen2.5-14B-Instruct", 14.7, "https://huggingface.co/Qwen/Qwen2.5-14B-Instruct"),
)


def processor_name():
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
                if isinstance(name, str) and name.strip():
                    return name.strip()
        except (OSError, ImportError):
            pass
    return platform.processor() or None


def cpu_info():
    architecture = platform.machine()
    flags = {"avx": None, "avx2": None}
    if architecture.lower() in ("amd64", "x86_64", "x86", "i386", "i686"):
        if sys.platform == "win32":
            try:
                if sys.getwindowsversion().build >= 19041:
                    probe = ctypes.WinDLL("kernel32").IsProcessorFeaturePresent
                    probe.argtypes = [ctypes.c_uint]
                    probe.restype = ctypes.c_int
                    flags = {"avx": bool(probe(39)), "avx2": bool(probe(40))}
            except (OSError, AttributeError):
                pass
        elif sys.platform.startswith("linux"):
            try:
                rows = [line.split(":", 1)[1].split() for line in Path("/proc/cpuinfo").read_text().splitlines()
                        if line.partition(":")[0].strip() == "flags"]
                if rows:
                    flags = {name: all(name in row for row in rows) for name in flags}
            except (OSError, ValueError):
                pass
    return {"name": processor_name(), "architecture": architecture,
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True), "instructions": flags}


def estimate_weights_gib(parameters_b, bits):
    if not math.isfinite(parameters_b) or not 0 < parameters_b <= 1000 or bits not in (4, 8, 16):
        raise ValueError("Use 0 < parameters_b <= 1000 and 4, 8 or 16 bits")
    return parameters_b * 10**9 * bits / 8 / 1024**3


def model_estimates(available_gib, bits=4):
    rows = []
    for name, parameters, source in CATALOG:
        weights = estimate_weights_gib(parameters, bits)
        budget = weights * 1.25 + 2
        rows.append({"name": name, "parameters_b": parameters, "bits": bits,
                     "ideal_weights_gib": round(weights, 2),
                     "planning_budget_gib": round(budget, 2),
                     "ram_budget_met": available_gib >= budget, "source": source})
    return rows


def readiness(available_gib):
    return {"kind": "available_ram_only", "level": (
        "limited" if available_gib < 4 else "small_models" if available_gib < 8
        else "moderate" if available_gib < 16 else "more_headroom")}

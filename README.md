# LocalAI Doctor

[![Tests](https://github.com/TheGaspyGames/localai-doctor/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TheGaspyGames/localai-doctor/actions/workflows/ci.yml)

A beginner-friendly, read-only diagnostic CLI for local AI setups. Ollama and LM Studio are entirely optional.

## Windows preview

See the [Windows guide](docs/windows.md) and [build runs](https://github.com/TheGaspyGames/localai-doctor/actions/workflows/windows-build.yml). Successful preview builds contain a portable executable, notices and SHA-256 checksum. No official release is claimed yet.

## Quick start

Install Python 3.10 or newer, clone this repository or download its ZIP, and open a terminal in the project folder.

```sh
python -m pip install -r requirements.txt
python doctor.py
python doctor.py --lang es
```

On Windows, use `py` if needed.

## Features

- OS, Python, CPU name (Windows registry when available), free space on the current volume, CPU architecture, core counts, OS-reported AVX/AVX2 availability, total and available RAM.
- Windows DXGI inventory with dedicated and shared memory reported separately.
- Model weight estimates at 4, 8 or 16 bits and a RAM-only readiness rubric. See [methodology](docs/hardware.md).
- Best-effort GPU inventory using NVIDIA SMI, Windows CIM, Linux DRM and macOS system_profiler.
- Dedicated video memory when reported by DXGI, NVIDIA SMI or Linux DRM; otherwise unknown. Shared memory is not treated as dedicated VRAM.
- Optional Ollama loopback checks and reported model capabilities.
- Opt-in LM Studio-compatible API check on port 1234; any compatible local API at that address may respond.
- Opt-in MCP JSON structure validation, without exposing configuration contents.
- English and Spanish terminal reports, JSON output, and optional local JSON export.
- Conservative CPU/RAM model-size guidance; not a benchmark or compatibility test.

```sh
python doctor.py --json
python doctor.py --json --share-safe
python doctor.py --lang es --bits 8
python doctor.py --lang es --lm-studio
python doctor.py --lang es --mcp-config path/to/config.json
python doctor.py --lang es --export report.json
python -m unittest discover -s tests -v
```

Export creates a new file only; existing files are not overwritten. The JSON format changed from 0.1.0. The CLI now defaults to a human-readable table.

The tool does not download or run models, change system settings, or send reports to external services. It probes the default loopback Ollama endpoint and local system tools. Additional checks require explicit flags. MCP configuration files are never executed; server names, commands, URLs, arguments, paths and credential values are omitted from the MCP report. Use --share-safe with --json or --export to omit local model identifiers and CPU/GPU names. It is not anonymization; review remaining hardware details before sharing.

## Status

Version 0.5.0 development preview. Version 0.4.0 was tested on a real Windows AMD Radeon system: DXGI reported dedicated and shared memory separately, and all three nominal precisions ran. The new executable must pass CI and real-user validation. Not affiliated with Ollama, LocalAI or Anthropic.

See [troubleshooting](docs/troubleshooting.md), [Spanish guide](docs/es.md), [contributing](CONTRIBUTING.md) and [roadmap](ROADMAP.md).

Maintained by TheGaspyGames with AI-assisted development. No adoption or download figures are claimed. MIT licensed.

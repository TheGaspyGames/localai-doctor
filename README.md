# LocalAI Doctor

A beginner-friendly, read-only diagnostic CLI for local AI setups. Ollama is entirely optional.

## Quick start

Install Python 3.10 or newer, clone this repository or download its ZIP, and open a terminal in the project folder.

```sh
python -m pip install -r requirements.txt
python doctor.py
python doctor.py --lang es
```

On Windows, use `py` if needed.

## Features

- OS, Python, total and available RAM.
- Best-effort GPU inventory using NVIDIA SMI, Windows CIM, Linux DRM and macOS system_profiler.
- VRAM when reported by NVIDIA SMI or Linux DRM; otherwise unknown. Shared memory is not treated as dedicated VRAM.
- Optional Ollama loopback checks and reported model capabilities.
- English and Spanish terminal reports, JSON output, and optional local JSON export.
- Conservative CPU/RAM model-size guidance; not a benchmark or compatibility test.

```sh
python doctor.py --json
python doctor.py --lang es --export report.json
python -m unittest discover -s tests -v
```

Export creates a new file only; existing files are not overwritten. The JSON format changed from 0.1.0. The CLI now defaults to a human-readable table.

The tool does not download or run models, change system settings, or send reports to external services. It probes only the default local Ollama endpoint and local system tools. Review model names and hardware information before sharing a report.

## Status

Version 0.2.0 development preview. Version 0.1.0 was run successfully on a real Windows PC without Ollama. New GPU detection needs real-hardware validation. AMD and Intel VRAM on Windows, MCP checks and LM Studio support are not implemented. Not affiliated with Ollama, LocalAI or Anthropic.

See [troubleshooting](docs/troubleshooting.md), [Spanish guide](docs/es.md), [contributing](CONTRIBUTING.md) and [roadmap](ROADMAP.md).

Maintained by TheGaspyGames with AI-assisted development. No adoption or download figures are claimed. MIT licensed.

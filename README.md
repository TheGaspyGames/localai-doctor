# LocalAI Doctor

A beginner-friendly, read-only diagnostic CLI for local AI setups. Built to help people understand their hardware and Ollama environment before troubleshooting models.

## Quick start

Install Python 3.10 or newer, clone this repository (or download its ZIP), and open a terminal in the project folder.

```sh
python -m pip install -r requirements.txt
python doctor.py
```

On Windows, use `py` instead of `python` if necessary. Ollama is optional; install it separately from its official website if needed.

## What it checks

- Operating system, Python version, total and available RAM.
- Whether the Ollama executable is on PATH.
- Whether the local Ollama HTTP service responds.
- Installed models and their reported capabilities (when provided by Ollama).

It does not download models, execute them, change settings, or transmit reports to an external service. It queries only the default loopback Ollama endpoint. Installed model names are displayed locally; review output before sharing it.

## Status

Early development (0.1.0). GPU/VRAM detection, MCP configuration checks and model-specific memory estimates are planned, not implemented. This is not affiliated with Ollama, LocalAI or Anthropic.

## Testing

```sh
python -m unittest discover -s tests -v
```

See [troubleshooting](docs/troubleshooting.md), [Spanish guide](docs/es.md), [contributing](CONTRIBUTING.md) and [roadmap](ROADMAP.md).

## Development

Maintained by TheGaspyGames. The initial code and documentation were generated with AI assistance; real-world validation and community feedback are welcome. No adoption or download figures are claimed.

MIT licensed.

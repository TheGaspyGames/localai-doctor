# Troubleshooting

## Ollama not reachable
Check whether Ollama is installed and running. The tool checks only 127.0.0.1:11434; custom ports and remote hosts are not supported yet. See https://ollama.com for installation instructions.

## Model capabilities are null
The local service may not provide capability metadata. This is unknown, not proof that a feature is unsupported. Check the model documentation.

## Low available RAM
Close unnecessary applications if appropriate. Model memory needs vary with quantization, context size and runtime. This version does not predict whether a model fits.

## Python cannot import psutil
Run python -m pip install -r requirements.txt using the same interpreter as doctor.py.

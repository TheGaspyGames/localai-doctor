# Troubleshooting

## GPU or VRAM unknown
GPU detection is best-effort. NVIDIA SMI requires a working driver and executable. Windows CIM identifies adapters but does not supply reliable dedicated memory for all devices; AMD/Intel VRAM is unknown on Windows. Linux DRM memory depends on driver support. macOS unified memory is not counted as dedicated VRAM.

## Ollama not reachable
Ollama is optional. Hardware checks still work. Only 127.0.0.1:11434 is checked.

## Model capabilities unknown
Metadata is not always available. Unknown is not proof of incompatibility.

## RAM guidance
The suggested model parameter ranges are conservative heuristics based on available RAM, intended for small quantized CPU models. Runtime, quantization, context and overhead vary; they do not guarantee a model will fit.

## Missing Python dependencies
Run python -m pip install -r requirements.txt using the same interpreter.

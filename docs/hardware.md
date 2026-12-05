# Hardware intelligence

DXGI reports dedicated video, dedicated system and shared system memory separately. Shared memory is not added to VRAM; dedicated memory may be reserved RAM on integrated graphics. Capacity is not available memory. Existing NVIDIA SMI/CIM fallbacks remain available.

Sources: [DXGI descriptor](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1), [adapter enumeration](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/nf-dxgi-idxgifactory1-enumadapters1), [CPU feature flags](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-isprocessorfeaturepresent).

The RAM-only readiness rubric is below 4 GiB limited, 4 to below 8 small models, 8 to below 16 moderate, and 16 or above more headroom. It is not a benchmark.

The catalog is illustrative, not a latest-model ranking. See publisher cards for parameter counts and licenses: [0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), [14B](https://huggingface.co/Qwen/Qwen2.5-14B-Instruct), [1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct), [7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct).

Ideal weights = parameters x nominal bits / 8 / 2^30 GiB. Illustrative budget = weights x 1.25 + 2 GiB. This is a heuristic, not a publisher requirement. Actual memory can exceed this estimate; no speed, GPU offload or compatibility is predicted.

Use --bits 4, --bits 8 or --bits 16. No models are downloaded or run.

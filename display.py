"""Localized, human-readable reports."""
from rich.console import Console
from rich.table import Table
from rich.text import Text

LABELS = {
    "en": {
        "system": "System", "python": "Python", "ram": "RAM (available / total)",
        "gpu": "Graphics", "unknown": "Unknown", "no_gpu": "No GPU identified",
        "path": "Ollama executable", "service": "Ollama local service",
        "yes": "Detected", "no": "Not detected", "offline": "Unavailable (optional)",
        "models": "Installed models", "guidance": "Starting point",
        "insufficient_headroom": "Less than 4 GiB free RAM: avoid assuming a model will fit.",
        "tier": "Consider a small quantized model in the {tier} parameter range for CPU inference.",
        "caveat": "Rough RAM-only guidance, not a compatibility guarantee. Context length, quantization and runtime matter.",
        "ollama_unavailable": "Ollama is optional. Hardware diagnostics work without it.",
        "model_limit": "Only the first 50 model entries were inspected.",
        "no_models": "No installed models reported.",
    },
    "es": {
        "system": "Sistema", "python": "Python", "ram": "RAM (disponible / total)",
        "gpu": "Gráficos", "unknown": "Desconocido", "no_gpu": "No se identificó una GPU",
        "path": "Ejecutable de Ollama", "service": "Servicio local de Ollama",
        "yes": "Detectado", "no": "No detectado", "offline": "No disponible (opcional)",
        "models": "Modelos instalados", "guidance": "Punto de partida",
        "insufficient_headroom": "Menos de 4 GiB libres: no asumas que un modelo cabrá en RAM.",
        "tier": "Considera un modelo cuantizado pequeño de {tier} parámetros para inferencia en CPU.",
        "caveat": "Orientación aproximada basada solo en RAM, no garantía de compatibilidad. Importan el contexto, la cuantización y el motor.",
        "ollama_unavailable": "Ollama es opcional. El diagnóstico de hardware funciona sin él.",
        "model_limit": "Solo se inspeccionaron las primeras 50 entradas.",
        "no_models": "No se encontraron modelos instalados.",
    },
}


def render_report(report, lang="en", console=None):
    console = console or Console()
    labels = LABELS[lang]
    table = Table(title="LocalAI Doctor 0.2.0", show_header=False)
    table.add_column(style="cyan")
    table.add_column()
    def add(label, value):
        # Treat names and metadata from local tools as text, not Rich markup.
        table.add_row(labels[label], Text(str(value)))
    add("system", report["os"])
    add("python", report["python"])
    add("ram", f'{report["ram_available_gib"]} / {report["ram_total_gib"]} GiB')
    if not report["gpus"]:
        add("gpu", labels["no_gpu"])
    for card in report["gpus"]:
        memory = card["vram_mib"]
        size = f"{memory} MiB" if memory is not None else labels["unknown"]
        add("gpu", f'{card["name"]} | VRAM: {size} ({card["source"]})')
    add("path", labels["yes" if report["ollama_on_path"] else "no"])
    add("service", labels["yes" if report["ollama_reachable"] else "offline"])
    for model in report["models"]:
        caps = model["capabilities"]
        add("models", f'{model["name"]}: ' + (", ".join(caps) if caps is not None else labels["unknown"]))
    tier = report["model_tier"]
    add("guidance", labels["insufficient_headroom"] if tier == "insufficient_headroom" else labels["tier"].format(tier=tier))
    console.print(table)
    console.print(Text(labels["caveat"], style="yellow"))
    for note in report["notes"]:
        console.print(Text(labels.get(note, note)))

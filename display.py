"""Localized, human-readable reports."""
from rich.console import Console
from rich.table import Table
from rich.text import Text

LABELS = {
    "en": {
        "disk": "Working volume free space",
        "cpu": "Processor",
        "architecture": "Architecture",
        "cores": "Cores (physical / logical)",
        "instructions": "CPU instructions",
        "supported": "Reported available",
        "unsupported": "Not reported available",
        "shared": "Shared system memory (not VRAM)",
        "readiness": "RAM-only readiness",
        "limited": "Limited headroom",
        "small_models": "Small models",
        "moderate": "Moderate headroom",
        "more_headroom": "More headroom",
        "estimates": "Illustrative model memory estimates",
        "model": "Model",
        "bits": "Bits",
        "weights": "Ideal weights (GiB)",
        "budget": "Planning budget (GiB)",
        "budget_status": "RAM budget",
        "budget_met": "Met",
        "budget_not_met": "Not met",
        "estimate_warning": "Budget = ideal weights x 1.25 + 2 GiB; not a measured requirement. KV cache, context and runtime may exceed it. No model was run.",
        "local_api": "Local compatible API (:1234)",
        "api_model": "API-reported model",
        "status_reachable": "Responding",
        "status_auth_required": "Authentication required",
        "status_unavailable": "Unavailable (optional)",
        "status_invalid_response": "Unexpected response",
        "mcp": "MCP config",
        "mcp_entry": "MCP entry",
        "mcp_checked": "Structure inspected (not executed)",
        "mcp_invalid_json": "Invalid JSON",
        "mcp_unreadable": "Cannot read file",
        "mcp_too_large": "File exceeds limit",
        "mcp_invalid_root": "Expected mcpServers object",
        "mcp_valid": "Basic structure valid",
        "issue_entry": "Expected object",
        "issue_transport": "Specify exactly one command or URL",
        "issue_command": "Invalid command",
        "issue_url": "Invalid HTTP(S) URL",
        "issue_args": "Expected string array for args",
        "issue_env": "Expected string mapping for env",
        "issue_headers": "Expected string mapping for headers",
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
        "disk": "Espacio libre del volumen actual",
        "cpu": "Procesador",
        "architecture": "Arquitectura",
        "cores": "Núcleos (físicos / lógicos)",
        "instructions": "Instrucciones CPU",
        "supported": "Disponible según sistema",
        "unsupported": "No disponible según sistema",
        "shared": "Memoria compartida (no VRAM)",
        "readiness": "Preparación según RAM",
        "limited": "Margen limitado",
        "small_models": "Modelos pequeños",
        "moderate": "Margen moderado",
        "more_headroom": "Mayor margen",
        "estimates": "Estimaciones orientativas de memoria",
        "model": "Modelo",
        "bits": "Bits",
        "weights": "Pesos ideales (GiB)",
        "budget": "Presupuesto (GiB)",
        "budget_status": "Margen RAM",
        "budget_met": "Suficiente según cálculo",
        "budget_not_met": "Inferior al cálculo",
        "estimate_warning": "Presupuesto = pesos ideales x 1,25 + 2 GiB; no es un requisito medido. La caché KV, el contexto y el motor pueden superar esa cifra. No se ejecutó ningún modelo.",
        "local_api": "API local compatible (:1234)",
        "api_model": "Modelo informado por API",
        "status_reachable": "Responde",
        "status_auth_required": "Requiere autenticación",
        "status_unavailable": "No disponible (opcional)",
        "status_invalid_response": "Respuesta inesperada",
        "mcp": "Configuración MCP",
        "mcp_entry": "Entrada MCP",
        "mcp_checked": "Estructura revisada (sin ejecutar)",
        "mcp_invalid_json": "JSON inválido",
        "mcp_unreadable": "No se pudo leer",
        "mcp_too_large": "Archivo demasiado grande",
        "mcp_invalid_root": "Se esperaba objeto mcpServers",
        "mcp_valid": "Estructura básica válida",
        "issue_entry": "Se esperaba un objeto",
        "issue_transport": "Especifica solo un comando o URL",
        "issue_command": "Comando inválido",
        "issue_url": "URL HTTP(S) inválida",
        "issue_args": "args debe ser una lista de textos",
        "issue_env": "env debe contener pares de textos",
        "issue_headers": "headers debe contener pares de textos",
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
    table = Table(title="LocalAI Doctor " + report.get("version", "0.5.0"), show_header=False)
    table.add_column(style="cyan")
    table.add_column()
    def add(label, value):
        # Treat names and metadata from local tools as text, not Rich markup.
        table.add_row(labels[label], Text(str(value)))
    add("system", report["os"])
    add("python", report["python"])
    cpu = report["cpu"]
    add("cpu", cpu["name"] or labels["unknown"])
    add("architecture", cpu["architecture"])
    add("cores", "{} / {}".format(cpu["physical_cores"] or labels["unknown"], cpu["logical_cores"] or labels["unknown"]))
    add("instructions", ", ".join("{}: {}".format(k.upper(), labels["unknown"] if v is None else labels["supported"] if v else labels["unsupported"]) for k, v in cpu["instructions"].items()))
    add("ram", f'{report["ram_available_gib"]} / {report["ram_total_gib"]} GiB')
    free = report.get("working_volume_free_gib")
    add("disk", labels["unknown"] if free is None else f"{free} GiB")
    if not report["gpus"]:
        add("gpu", labels["no_gpu"])
    for card in report["gpus"]:
        memory = card["vram_mib"]
        size = f"{memory} MiB" if memory is not None else labels["unknown"]
        add("gpu", f'{card["name"]} | VRAM: {size} ({card["source"]})')
        if "shared_system_mib" in card:
            add("shared", "{} MiB".format(card["shared_system_mib"]))
    add("path", labels["yes" if report["ollama_on_path"] else "no"])
    add("service", labels["yes" if report["ollama_reachable"] else "offline"])
    for model in report["models"]:
        caps = model["capabilities"]
        add("models", f'{model["name"]}: ' + (", ".join(caps) if caps is not None else labels["unknown"]))
    if "local_api" in report:
        api = report["local_api"]
        add("local_api", labels.get("status_" + api["status"], labels["unknown"]))
        for name in api["models"]:
            add("api_model", name)
    if "mcp" in report:
        mcp = report["mcp"]
        add("mcp", labels.get("mcp_" + mcp["status"], labels["unknown"]))
        for entry in mcp["servers"]:
            result = labels["mcp_valid"] if not entry["issues"] else ", ".join(labels.get("issue_" + issue, issue) for issue in entry["issues"])
            add("mcp_entry", "#{}: {}".format(entry["index"], result))
    tier = report["model_tier"]
    add("guidance", labels["insufficient_headroom"] if tier == "insufficient_headroom" else labels["tier"].format(tier=tier))
    add("readiness", labels[report["readiness"]["level"]])
    console.print(table)
    estimates = Table(title=labels["estimates"])
    for column in ("model", "bits", "weights", "budget", "budget_status"):
        estimates.add_column(labels[column])
    for row in report["model_estimates"]:
        estimates.add_row(row["name"], str(row["bits"]), str(row["ideal_weights_gib"]), str(row["planning_budget_gib"]), labels["budget_met"] if row["ram_budget_met"] else labels["budget_not_met"])
    console.print(estimates)
    console.print(Text(labels["estimate_warning"], style="yellow"))
    console.print(Text(labels["caveat"], style="yellow"))
    for note in report["notes"]:
        console.print(Text(labels.get(note, note)))

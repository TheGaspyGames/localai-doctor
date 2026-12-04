# Guía en español

LocalAI Doctor analiza el entorno local sin modificarlo. Necesitas Python 3.10 o superior.

1. Descarga el repositorio y abre una terminal en su carpeta.
2. Ejecuta `python -m pip install -r requirements.txt`.
3. Ejecuta `python doctor.py` (en Windows puedes usar `py`).

El informe muestra RAM en GiB, versión de Python, disponibilidad de Ollama y capacidades declaradas por los modelos. Un valor null significa que la capacidad no se pudo determinar; no implica incompatibilidad. Las capacidades declaradas no garantizan que una integración MCP funcione.

Si compartes un informe, elimina nombres de modelos privados y cualquier dato que no quieras publicar.

# Guía en español

Necesitas Python 3.10 o superior. Ollama es opcional.

1. Descarga el repositorio y abre una terminal en la carpeta.
2. Ejecuta `python -m pip install -r requirements.txt`.
3. Ejecuta `python doctor.py --lang es`.

El informe muestra RAM, GPU detectadas, VRAM cuando puede medirse y el estado de Ollama. Un valor desconocido no indica un fallo. En Windows, la memoria de AMD e Intel se deja desconocida para evitar cifras engañosas. En macOS tampoco se equipara memoria unificada a VRAM dedicada.

Las sugerencias de tamaño de modelo son aproximaciones basadas en RAM disponible, no pruebas de compatibilidad.

Para exportar: `python doctor.py --lang es --export report.json`. No sobrescribe archivos existentes. Para automatizar: `python doctor.py --json`. Revisa la información privada antes de compartir informes.

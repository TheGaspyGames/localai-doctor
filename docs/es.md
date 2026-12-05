# Guía en español

Necesitas Python 3.10 o superior. Ollama es opcional.

1. Descarga el repositorio y abre una terminal en la carpeta.
2. Ejecuta `python -m pip install -r requirements.txt`.
3. Ejecuta `python doctor.py --lang es`.

El informe muestra RAM, GPU detectadas, VRAM cuando puede medirse y el estado de Ollama. Un valor desconocido no indica un fallo. En Windows se intenta consultar DXGI; si falla, la memoria de AMD e Intel puede quedar desconocida. En macOS tampoco se equipara memoria unificada a VRAM dedicada.

Las sugerencias de tamaño de modelo son aproximaciones basadas en RAM disponible, no pruebas de compatibilidad.

Para exportar: `python doctor.py --lang es --export report.json`. No sobrescribe archivos existentes. Para automatizar: `python doctor.py --json`. Revisa la información privada antes de compartir informes.

## Integraciones opcionales

Con `python doctor.py --lang es --lm-studio` se consulta únicamente la API local compatible con OpenAI en 127.0.0.1:1234. Puede corresponder a LM Studio u otro servidor compatible. No ejecuta ni descarga modelos. Si requiere autenticación, se informa sin pedir tokens.

Para validar la estructura de un JSON con `mcpServers`: `python doctor.py --lang es --mcp-config ruta/config.json`. No se ejecutan comandos ni se conectan servidores MCP. El informe solo muestra índices y problemas; no incluye nombres ni valores de configuración. No verifica el funcionamiento de un servidor ni admite todos los formatos de configuración.

## Hardware Intelligence

DXGI diferencia memoria dedicada y compartida. La memoria compartida no se suma a la VRAM. Usa `python doctor.py --lang es --bits 8` para cambiar la precisión nominal. Los cálculos no garantizan compatibilidad. Consulta [la metodología](hardware.md).

## Vista previa para Windows

Consulta [la guía de Windows](windows.md). El ejecutable se genera en GitHub Actions; solo se puede descargar cuando la compilación finaliza correctamente. Para compartir un informe reducido, usa `python doctor.py --json --share-safe` o `python doctor.py --share-safe --export informe-publico.json`. No garantiza anonimato.

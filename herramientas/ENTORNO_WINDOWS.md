# Preparación en Windows

1. Extraigan completamente el ZIP del equipo. Abran la carpeta en VS Code.
2. Comprueben Python con `py --version`. Usen la versión que ya funcionó en las prácticas.
3. Si necesitan un entorno nuevo: `py -m venv .venv`. En PowerShell pueden usar `.\.venv\Scripts\python.exe` directamente sin cambiar políticas de ejecución.
4. Instalen solo lo necesario: `.\.venv\Scripts\python.exe -m pip install -r herramientas/requirements_sugeridos.txt`. El archivo es orientativo, sin versiones fijadas; registren las versiones efectivamente usadas. No exige LLM.
5. Para web: `.\.venv\Scripts\python.exe -m playwright install chromium`. Abran un navegador con un ejercicio anterior para comprobarlo. El verificador de módulos no demuestra que Chromium esté instalado.
6. OCR: Tesseract debe estar instalado como en el laboratorio anterior; `tesseract --version` y `tesseract --list-langs`. Usen español si está disponible o documenten inglés. pytesseract por sí solo no instala el motor. Pueden emplear otra ruta OCR ya conocida y probada.
7. Ejecuten `.\.venv\Scripts\python.exe herramientas/verificar_entorno.py`. Configuren PAD con la ruta real del mismo intérprete; no supongan que `python` apunta a él.
8. Comprueben Power Automate Desktop, creación/guardado de un libro con Excel y lectura de CSV UTF-8 (separador coma, punto decimal). Prueben espacios/acentos en las rutas. No se incluyen libros finales ni flujos resueltos: son entregables del equipo.
9. Elijan el correo disponible: Outlook compatible con las acciones de su instalación, conector permitido o mecanismo institucional probado. No se da por resuelta licencia, conector, autenticación ni compatibilidad de una edición de Outlook. Si usan interfaz web, pueden acordar Playwright para esa parte. Prueben mensaje y adjunto recibido en el buzón de prueba. No guarden contraseñas en código.
10. Para monitor/auditor: `py herramientas/servidor_pruebas.py`; abrir la URL indicada en EMPEZAR.md. No requiere paquetes externos. Puerto predeterminado 8030; `--port 8031` lo cambia y exige actualizar las entradas locales.

## Estado del primer hito

Marquen y evidencien: Python, Chromium, PAD, Excel, envío/recepción, fuente real y, si corresponde, OCR/token. Este paquete no instala aplicaciones ni crea cuentas. El proceso es atendido; no requiere programación en nube. Si una dependencia institucional impide avanzar, acuerden una alternativa antes de programar todo el bot.

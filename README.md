# Monitor cambiario para presupuestos de compra

Integrantes: Derek Monter Palafox, Renata Valle Barrientos

## Qué hace
Consulta la serie Banxico SF43718 (Pesos por Dólar, FIX), valida los datos, evalúa una cartera ficticia en USD contra presupuestos en MXN, genera el libro `salida/Monitor_Cambiario.xlsx`, verifica 3 fechas en la web del cuadro CF102 con Playwright y se orquesta mediante Power Automate Desktop (`Orquestador_Monitor_Cambiario`) enviando el reporte al correo `240300955@ucaribe.edu.mx`.

## Herramientas y versiones
- Python 3.15.2
- Librerías: pandas 3.1.1, openpyxl 3.1.5, requests 2.34.2, python-dotenv 1.2.4, Playwright 1.65.2 (Chromium), tzdata 2026.6
- Power Automate Desktop 
- Microsoft Excel 

## Instalación
1. `python -m venv venv` y `venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. `playwright install chromium`

## Configuración
1. Crea un archivo `.env` en la raíz del proyecto con tu token de Banxico (`BMX_TOKEN=tu_token`). `.env` está en `.gitignore` y NO se sube al repositorio.
2. Revisa `config/config.json` (serie `SF43718`, período, fecha de corte, redondeo, URL del cuadro `CF102` y correo de destino).
3. La cartera base está en `recursos/04_monitor_cambiario/cartera.csv`.

## Ejecución
- Pipeline Python: `python src/main.py --modo real` (o `--modo simulado` / `--modo respaldo`)
- Verificación web: `python src/verificar_playwright.py`
- Preparación de reporte: `python src/reporte.py`
- Orquestación completa: flujo PAD `Orquestador_Monitor_Cambiario` (ver carpeta `pad/`)
- Pruebas unitarias rápidas: `python src/autopruebas.py`

## Flujo
```mermaid
flowchart LR
  A[cartera.csv] --> D[consulta_banxico]
  B[Banxico SIE-API SF43718] --> D --> E[validar] --> F[evaluar] --> G[Excel]
  G --> H[verificar_playwright]
  G --> I[reporte]
  H --> I --> J[PAD: correo + verificar recepción]
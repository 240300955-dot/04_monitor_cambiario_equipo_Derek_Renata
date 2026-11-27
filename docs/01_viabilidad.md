# Hito 48 horas — Viabilidad (1 página)

**Proyecto:** Práctica 4 — Monitor cambiario para presupuestos de compra
**Equipo:** Derek Monter, Renata Valle|

## Problema
Un laboratorio tiene compras en dólares y presupuestos en pesos. Necesita saber qué partidas exceden su presupuesto al tipo de cambio FIX.

## Usuarios
Responsable de compras del laboratorio (recibe el correo y el Excel).

## Entradas
* `cartera.csv` (10 partidas ficticias; USD unitarios, presupuesto MXN).
* `config.json` (serie, período, fecha de corte, redondeo, rutas) sin token.
* Serie Banxico SF43718 (Pesos por Dólar, FIX) vía SIE-API; token en `.env` (fuera del repo).

## Salidas
* `Monitor_Cambiario.xlsx` (Cartera, Serie, Evaluación, Escenarios, Incidencias, Ejecuciones).
* Correo de prueba con resumen y Excel adjunto.
* Respaldos de la fuente, bitácora y evidencias (capturas).

## Fuente elegida y respaldo
API SIE de Banxico (SF43718). Verificación en la web (cuadro CF102) con Playwright. Respaldo: muestra guardada con su fecha original (se declara como respaldo).

## Alcance
Solo importes de artículos (sin envío, comisiones ni impuestos). Atendido (no servicio permanente). Sin OCR ni LLM en el mínimo.

## Herramientas
Python (consulta, validación, cálculo, Excel), Playwright (verificación web), Power Automate Desktop (orquestación, lectura de estado, correo).

## Intercambio entre etapas
Archivos en `intercambio/`: `run.json`, `estado.json` (`OK | PARCIAL | ERROR | RESPALDO`), `serie_validada.csv`, `evaluacion.csv`, `escenarios.csv`, `resumen.json`, `verificacion.json`, `correo_*.txt`.

## Reparto del trabajo
| Integrante | Análisis | Implementación | Pruebas |
| :--- | :--- | :--- | :--- |
| Derek Monter | Revisión de serie SF43718 y reglas | Scripts Python y configuración | Pruebas unitarias y modo real |
| Renata Valle | Validación de cartera y escenarios | Playwright y Power Automate Desktop | Matriz de pruebas y evidencias |

## Restricciones y riesgos
Token con código de seguridad manual; días sin publicación; Excel abierto bloquea el guardado; caída de la web de Banxico.

## Esquema
cartera -> API Banxico -> validación -> cálculo/escenarios -> Excel -> Playwright verifica -> PAD envía correo -> PAD comprueba recepción

## Evidencias del hito
* [ ] Consulta real funcionando
* [ ] 3 observaciones verificadas a mano
* [x] Correo de prueba recibido
* [x] Excel abre desde PAD
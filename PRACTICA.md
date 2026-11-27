# Práctica 4 · Monitor cambiario para presupuestos de compra

## Material de laboratorio suministrado

El paquete incluye recursos listos en **recursos/04_monitor_cambiario/**. Lean primero su EMPEZAR.md y **herramientas/ENTORNO_WINDOWS.md**. Los documentos y casos controlados ya están preparados: no tienen que fabricarlos cuando el enunciado original lo sugiera. Los archivos de entrada son insumos, no soluciones del bot. El Excel final, los scripts de automatización y el flujo PAD los desarrolla el equipo.

El servidor local es solo un banco de pruebas y respaldo identificado; no sustituye toda consulta real salvo cambio de alcance aprobado. La preparación de correo y acceso institucional se comprueba en el primer hito.


**Equipo:** 2 o 3 integrantes. **Duración:** dos semanas. **Presentación:** evaluaciones finales; fechas por confirmar.

## 1. Situación y resultado esperado

Un laboratorio tiene una cartera de compras en dólares y presupuestos en pesos. Construyan una automatización que consulte una serie oficial, actualice el costo estimado y avise qué partidas exceden el presupuesto. Es un ejercicio de control presupuestario, sin predicción, inversión ni transacciones.

**Recorrido:** cartera ficticia → serie Banxico → validación → conversiones y escenarios → Excel → correo. Playwright puede automatizar consulta/descarga o verificar la fuente obtenida por API; PAD coordina archivos, Excel y correo.

## 2. Fuente y datos iniciales

Usen la serie **SF43718, Pesos por Dólar, FIX**, documentada en el [SIE-API de Banxico](https://www.banxico.org.mx/SieAPIRest/service/v1/token). Unidad: pesos por dólar; conviertan multiplicando USD por MXN/USD. Contrasten nombre y metadatos al ejecutar, sin mezclar FIX con fecha de liquidación.

Consulta web: [Tipos de cambio diarios, cuadro CF102](https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?sector=6&accion=consultarCuadro&idCuadro=CF102&locale=es). Documentación: https://www.banxico.org.mx/SieAPIRest/swagger/index.html . La API requiere token; su preparación manual corresponde al equipo/docente y debe quedar lista en el primer hito. No automaticen la resolución del código de seguridad. Guarden el token localmente, fuera del repositorio y de las capturas; prefieran el encabezado Bmx-Token a incluirlo en URL.

Pueden elegir exportación web si resulta más viable. Recuperen diez observaciones publicadas, ampliando el período si hay fines de semana o días sin dato. Guarden la descarga/respuesta con parámetros y fecha como respaldo identificado; no la presenten como consulta actual ante una caída.

Cartera ficticia; importes unitarios en USD, presupuestos de partida en MXN:

| ID | Concepto | Cantidad | Unitario USD | Presupuesto MXN |
|---|---|---:|---:|---:|
| C01 | Mini PC | 2 | 300 | 12000 |
| C02 | Monitor | 3 | 120 | 7000 |
| C03 | Teclado | 5 | 15 | 1500 |
| C04 | Mouse | 5 | 10 | 1000 |
| C05 | Audífonos | 3 | 25 | 1500 |
| C06 | SSD | 4 | 45 | 3500 |
| C07 | Memoria RAM | 4 | 35 | 2800 |
| C08 | Cámara web | 2 | 40 | 1700 |
| C09 | Adaptador USB | 5 | 12 | 1200 |
| C10 | Switch de red | 1 | 80 | 1500 |

No son precios de mercado. La cartera excluye envío, comisiones e impuestos; el reporte debe declarar que calcula exclusivamente importes de artículos. Introduzcan errores solo en una copia de pruebas, no en la cartera base.

## 3. Metodología

### Etapa 1 · Explorar la serie y preparar entradas

Encuentren FIX y registren identificador, título, unidad, periodicidad y significado de la fecha. Comprueben tres observaciones manualmente. Diferencien fecha del dato y fecha/hora de consulta. Eviten usar filas posteriores a la fecha de corte de su ejecución.

Diseñen archivos para cartera y configuración: serie, período, fecha de corte y reglas de redondeo. Una política válida es redondear cada partida a dos decimales y sumar esos valores; documenten la que elijan.

**Comprobación:** acceso real, diez datos disponibles, token o exportación viable y correo probado. **Ustedes deciden:** mecanismo y configuración.

### Etapa 2 · Recuperar y validar datos

Automatizen la descarga o consulta. Si usan API, Playwright debe verificar en la web al menos tres valores/fechas o los metadatos y una exportación equivalente. Si usan interfaz, comprueben que la descarga contiene la serie correcta y no otra columna del cuadro.

Distingan número válido, dato no disponible, serie vacía y fallo técnico. No conviertan marcadores de ausencia en cero. Ordenen fechas y seleccionen el último dato publicado no posterior al corte, registrando su antigüedad. La falta de dato en sábado no implica un error del bot.

**Comprobación:** tres valores coinciden con la fuente; duplicados por serie/fecha están controlados. **Ustedes deciden:** conversión, controles y esperas.

### Etapa 3 · Evaluar cartera y escenarios

Calculen con reglas: subtotal USD = cantidad × unitario; estimado MXN = subtotal × tipo de cambio; diferencia = estimado − presupuesto; porcentaje sobre presupuesto = diferencia / presupuesto × 100. Si el presupuesto es cero o inválido, no dividan: marquen revisión.

Ejemplo ficticio: C01 suma 600 USD. Con tipo 20.00 MXN/USD cuesta 12000 MXN y coincide con su presupuesto. Con 21.00 cuesta 12600: excede 600 MXN, equivalentes al 5 %. Son escenarios de prueba, no cotizaciones oficiales.

Reevalúen la cartera con tres observaciones históricas reales elegidas del conjunto descargado. Mantengan esos escenarios separados de la evaluación de referencia. El FIX es un indicador para la estimación; no equivale necesariamente a un precio bancario ejecutable.

**Comprobación:** tres cálculos manuales y estados correctos ante presupuestos iguales, superiores e inválidos. **Ustedes deciden:** fórmulas y estructura.

### Etapa 4 · Historial y Excel

Excel: Cartera, Serie, Evaluación, Escenarios e Incidencias. Conserven fecha de referencia, unidad, fuente, ejecución y evidencia de cada evaluación.

Ejecuten dos veces. Si no hay nuevo FIX, no dupliquen la observación por serie/fecha, pero pueden conservar otro registro de consulta. Si un valor oficial se revisa para una fecha ya guardada, registren la revisión en vez de sobrescribir sin rastro. Un error de red no permite afirmar que se actualizó el tipo de cambio.

**Comprobación:** segunda ejecución e importación repetida no inflan el historial. **Ustedes deciden:** claves, revisión y recuperación.

### Etapa 5 · Reportar

Correo de prueba: fecha de referencia y consulta, tipo usado, total estimado, suma presupuestada, partidas excedidas y casos no evaluables. Si hay partidas inválidas, etiqueten los totales como parciales e indiquen cobertura; no sumen silenciosamente menos de diez. Adjuntar Excel y comprobar recepción.

**Comprobación:** desde una alerta, reconstruyan el cálculo y la observación oficial. PAD no debe enviar un archivo anterior como evaluación nueva si la etapa previa falló.

## 4. OCR y LLM

No son necesarios en el mínimo. Como ampliación, OCR puede extraer importe/moneda de una cotización ficticia escaneada y añadir una partida tras revisión. Un LLM puede redactar una explicación a partir de números validados, sin predecir tendencias ni alterar cálculos. Declaren simulación y no contraten servicios por obligación.

## 5. Pruebas y entrega

Prueben consulta normal, segunda ejecución sin novedad, fecha sin publicación, presupuesto cero, importe inválido, error de conexión y escenarios 20/21 del ejemplo. Documenten esperado, obtenido y evidencia. La muestra de respaldo debe conservar su fecha original.

En 48 horas: acceso, cartera y tres observaciones verificadas. Semana 1: serie → cálculos → Excel. Semana 2: escenarios, correo y recuperación.

Entreguen scripts, flujo PAD, cartera, configuración sin token, muestras de fuente, Excel, bitácora, matriz, README y video. Rigen condiciones comunes, rúbrica y exposición.

## 6. Preguntas para defender

¿Por qué multiplican y no dividen? ¿Qué fecha representa la serie? ¿Qué ocurre en un día sin publicación? ¿Qué gastos no están incluidos? ¿Cómo distinguen consulta repetida de nueva observación oficial?

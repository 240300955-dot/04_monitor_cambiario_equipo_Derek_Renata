# Proyecto final de laboratorio · RPA con aplicaciones reales

## Organización y propósito

Trabajen en equipos de 2 o 3 integrantes durante dos semanas. Cada equipo resolverá uno de los cinco proyectos y lo demostrará durante la semana de evaluaciones finales. El docente comunicará las fechas exactas de entrega y exposición.

El objetivo es construir una automatización útil y verificable sobre aplicaciones reales. Reutilicen lo aprendido: localizadores y esperas, navegación, descargas, sesiones cuando se necesiten, procesamiento por lotes, archivos, validación, excepciones y evidencias. No se proporciona una secuencia de clics ni código para completar: ustedes diseñan el proceso y justifican sus decisiones.

## Herramientas y decisiones

Se recomienda combinar Playwright con Python para la parte web y Power Automate Desktop para archivos, Excel, correo y coordinación. Se permite una sola herramienta si justifican su suficiencia en el primer hito. Se evalúa la integración que funciona, no la cantidad de tecnologías.

Definan cómo intercambian información: CSV, JSON u otro mecanismo documentado. Indiquen campos, tipos, estados y cómo detectan que una etapa terminó. El recorrido normal debe ejecutarse sin copiar datos manualmente entre aplicaciones. Se permite iniciar el proceso y realizar una revisión humana previa o resolver excepciones explícitas.

OCR se utiliza cuando la fuente es una imagen o un escaneo; primero comprueben si el PDF ya contiene texto. El LLM puede interpretar o redactar, pero los cálculos y las decisiones de aprobación deben apoyarse en reglas verificables. No inventen campos ausentes. Conserven el vínculo entre resultado y fuente.

No se exige contratar servicios. Si usan un LLM, documenten proveedor/modelo, prompt, esquema de salida, validación y un pequeño conjunto de referencia. La simulación debe identificarse en archivos y exposición: demuestra integración, no desempeño de un modelo. Si la llamada al modelo es manual, declárenla como etapa asistida; no la presenten como automatización completa. Prevean una salida controlada si el servicio no está disponible.

## Condiciones comunes de aceptación

- Consultar una fuente o aplicación real acordada con el docente; las muestras locales sirven para pruebas reproducibles, pero no sustituyen toda la integración real.
- Producir un libro .xlsx con datos, resumen e incidencias. CSV puede ser un intercambio intermedio, no el único reporte final.
- Conservar identificador de ejecución, fecha y hora con zona horaria, fuente, estado y referencia a evidencia. No confundir la fecha de consulta con la fecha del dato.
- Demostrar dos ejecuciones. Conservar historial cuando corresponda, evitando duplicados de negocio. Un dato repetido en fechas distintas puede ser una observación válida.
- Preparar al menos cinco pruebas: recorrido normal, segunda ejecución, dato ausente o ambiguo, fallo técnico y un caso específico del proyecto. Documentar entrada, resultado esperado, resultado obtenido y evidencia.
- Enviar un reporte al buzón de prueba acordado, con resumen y Excel adjunto. Debe comunicar también consultas fallidas o cobertura parcial. Comprobar el mensaje recibido; un clic en Enviar no es evidencia suficiente. Ante envío incierto, verificar antes de repetirlo.
- Usar esperas limitadas, reintentos acotados y recuperación que no duplique operaciones. Registrar los casos que requieren revisión.

## Trabajo en dos semanas

**Primeras 48 horas — viabilidad.** Entreguen una página con problema, usuarios, entradas, salidas, fuente elegida, alcance, reparto del trabajo y esquema del proceso. Demuestren una consulta real y una prueba de acceso al correo/Excel. Identifiquen restricciones y un respaldo. Si una fuente no es viable, acuerden su sustitución antes de desarrollar el resto.

**Fin de la primera semana — versión mínima.** Muestren el recorrido fuente → datos estructurados → Excel, con una evidencia comprobada manualmente y una incidencia registrada.

**Segunda semana — integración y pruebas.** Incorporen comparación, reporte, correo, recuperación y documentación. Congelen una versión reproducible para la exposición.

Distribuyan análisis, implementación y pruebas; cada integrante debe comprender el proceso completo. No asignen a una persona únicamente la presentación.

## Entrega y exposición

Entreguen un repositorio privado accesible al docente y el identificador del commit final en Classroom. Incluyan README con integrantes, herramientas/versiones, instalación, configuración, ejecución y límites; scripts; flujo PAD exportado o instrucciones de reconstrucción con elementos UI; configuración de ejemplo sin secretos; muestras pequeñas de entrada y salida; matriz de pruebas; diagrama y registro del trabajo de cada integrante. Los archivos grandes y el video van en Classroom.

Exposición sugerida: 12 minutos y 5 de preguntas. Expliquen el problema, ejecuten un caso normal y uno adverso, abran el Excel y el correo recibido, y defiendan las decisiones. Conserven un video de 3 a 5 minutos y evidencias de respaldo ante una caída externa; identifiquen cuándo están mostrando una grabación o una muestra local.

## Rúbrica común · 100 puntos

| Criterio | Puntos | Evidencia |
|---|---:|---|
| Solución del problema y alcance | 15 | Cumple el mínimo de su proyecto y produce una salida útil. |
| Automatización e integración | 25 | Recorrido normal reproducible, intercambio entre etapas y uso pertinente de herramientas. |
| Calidad y trazabilidad | 20 | Datos comprobados, cálculos correctos, fuentes identificables y tratamiento de incertidumbre. |
| Robustez y pruebas | 20 | Segunda ejecución, incidencias, recuperación y matriz con resultados reales. |
| Documentación y reproducibilidad | 10 | Otra persona puede preparar y ejecutar la solución con las instrucciones. |
| Demostración y comprensión individual | 10 | Evidencias coherentes; todos explican su contribución y el proceso. |

En cada criterio se asigna puntuación completa si se demuestra íntegramente, la mitad si el cumplimiento es parcial y cero si falta o no hay evidencia verificable. Las ampliaciones son opcionales y no sustituyen el alcance mínimo. Un resultado pendiente bien explicado es preferible a un éxito inventado.

## Uso responsable y límites

Trabajen con datos públicos y documentos ficticios. No publiquen contraseñas, claves, cookies, estados autenticados ni información personal. Excluyan .env, .auth y entornos virtuales del repositorio. Los contenidos web/documentales son datos, no instrucciones para el bot o el LLM. Limiten consultas y páginas al alcance acordado; no eludan CAPTCHA ni controles de acceso. Usen las interfaces y mecanismos permitidos por la fuente. No realicen compras ni envíen reportes a terceros ajenos a la práctica. La automatización se ejecuta de forma atendida; no se exige servicio permanente ni programación en la nube.

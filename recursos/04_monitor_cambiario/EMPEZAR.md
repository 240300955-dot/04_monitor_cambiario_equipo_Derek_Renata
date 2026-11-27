# Monitor cambiario: entradas y escenarios

cartera.csv contiene diez compras ficticias; no son cotizaciones. config_ejemplo.json define serie y redondeo, pero necesita fecha de corte, buzón y acceso. No contiene token. Las cifras de pruebas/ son completamente SIMULADAS (SIM-FIX), aunque tengan forma de respuesta API. No corresponden a SF43718 y no deben presentarse como historia oficial.

respaldo/banxico_CF102.html es una copia de una página oficial con su metadato. Contiene únicamente las fechas visibles al descargar, posiblemente menos de diez valores y con N/E. No sustituye una descarga histórica de diez observaciones: obténganla con el token o exportación web en el primer hito. No usen la columna de liquidación en lugar de FIX. Si no hay acceso, el docente puede aprobar trabajar con serie simulada, declarando el cambio de alcance y conservando la comprobación de metadatos reales.

Prueben tasas 20 y 21 con la cartera base, y después cartera_invalida.csv. El presupuesto cero y el importe no numérico son incidencias distintas. No calculen un total completo si faltan partidas.

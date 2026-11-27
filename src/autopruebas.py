"""Pruebas rápidas sin red ni Excel. Ejecuta: python src/autopruebas.py
Sirven como evidencia (copia la salida a tu matriz de pruebas)."""
from decimal import Decimal
from evaluar import evaluar_partida, resumir
from validar import clasificar
from verificar_playwright import extraer_fix

ok = 0


def chequeo(nombre, condicion):
    global ok
    print(("PASA  " if condicion else "FALLA ") + nombre)
    ok += bool(condicion)


c01 = {
    "id": "C01",
    "concepto": "Mini PC",
    "cantidad": "2",
    "unitario_usd": "300",
    "presupuesto_mxn": "12000",
}
f20 = evaluar_partida(c01, Decimal("20.00"))
f21 = evaluar_partida(c01, Decimal("21.00"))

chequeo("C01 a 20.00 -> 12000, IGUAL", f20["estimado_mxn"] == 12000 and f20["estado"] == "IGUAL")
chequeo(
    "C01 a 21.00 -> 12600, EXCEDE 600 (5%)",
    f21["estimado_mxn"] == 12600
    and f21["diferencia_mxn"] == 600
    and f21["pct_sobre_presupuesto"] == 5.0
    and f21["estado"] == "EXCEDE",
)
chequeo("C01 a 19.00 -> DENTRO", evaluar_partida(c01, Decimal("19.00"))["estado"] == "DENTRO")
chequeo(
    "Presupuesto 0 -> REVISAR sin dividir",
    evaluar_partida({**c01, "presupuesto_mxn": "0"}, Decimal("21"))["estado"] == "REVISAR",
)
chequeo(
    "Presupuesto vacío -> REVISAR",
    evaluar_partida({**c01, "presupuesto_mxn": ""}, Decimal("21"))["estado"] == "REVISAR",
)
chequeo(
    "Unitario 'abc' -> REVISAR",
    evaluar_partida({**c01, "unitario_usd": "abc"}, Decimal("21"))["estado"] == "REVISAR",
)
chequeo(
    "Cantidad negativa -> REVISAR",
    evaluar_partida({**c01, "cantidad": "-1"}, Decimal("21"))["estado"] == "REVISAR",
)

filas = [f21, evaluar_partida({**c01, "id": "C02", "presupuesto_mxn": "0"}, Decimal("21"))]
r = resumir(filas)
chequeo(
    "Total parcial declarado (1 de 2)",
    r["parcial"] and r["n_evaluadas"] == 1 and "PARCIAL" in r["tipo_total"],
)

chequeo("'N/E' NO se convierte en 0", clasificar("N/E") == (None, "no_disponible"))
chequeo("Vacío NO se convierte en 0", clasificar("") == (None, "no_disponible"))
chequeo("Valor 20.5100 es válido", clasificar("20.5100") == (20.51, "valido"))
chequeo("Valor 0 es inválido", clasificar("0") == (None, "invalido"))

tabla = [
    ["Fecha", "FIX", "Fecha de liquidación"],
    ["24/11/2026", "20.8000", "26/11/2026"],
    ["25/11/2026", "20.9000", "27/11/2026"],
]
web, idx = extraer_fix(tabla, ["2026-11-24", "2026-11-25", "2026-11-23"])
chequeo(
    "Playwright toma la columna FIX (no la de liquidación)",
    idx == 1 and web["2026-11-24"] == 20.8 and web["2026-11-25"] == 20.9,
)
chequeo("Fecha ausente en la web -> None (no verificado)", web["2026-11-23"] is None)

print(f"\n{ok} pruebas pasaron")
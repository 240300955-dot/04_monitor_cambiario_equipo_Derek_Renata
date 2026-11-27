"""Etapa 3: evalúa la cartera con el tipo de referencia y arma los escenarios."""
import json
from decimal import Decimal
import pandas as pd
from comun import ruta, a_decimal, r2, norm, incidencia, escribir_estado, exigir_etapa_previa

COLUMNAS = ["id", "concepto", "cantidad", "unitario_usd", "presupuesto_mxn"]


def leer_cartera(path):
    """Lee cartera.csv tolerando nombres de columna distintos (acentos, mayúsculas, USD...)."""
    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    mapa = {}
    for c in df.columns:
        n = norm(c)
        if n.startswith("id") and "id" not in mapa:
            mapa["id"] = c
        elif "concepto" in n or "descripcion" in n:
            mapa["concepto"] = c
        elif "cantidad" in n:
            mapa["cantidad"] = c
        elif "unitario" in n or "preciounit" in n:
            mapa["unitario_usd"] = c
        elif "presupuesto" in n:
            mapa["presupuesto_mxn"] = c

    faltan = [k for k in COLUMNAS if k not in mapa]
    if faltan:
        raise ValueError(
            f"cartera.csv no tiene columnas para: {faltan}. Columnas vistas: {list(df.columns)}"
        )
    out = df[[mapa[k] for k in COLUMNAS]].copy()
    out.columns = COLUMNAS
    return out.to_dict("records")


def evaluar_partida(item, tc):
    """Reglas del enunciado. Presupuesto cero/inválido -> REVISAR (sin dividir)."""
    cant = a_decimal(item["cantidad"])
    uni = a_decimal(item["unitario_usd"])
    pres = a_decimal(item["presupuesto_mxn"])
    motivos = []

    if cant is None or cant <= 0:
        motivos.append("cantidad inválida")
    if uni is None or uni <= 0:
        motivos.append("unitario USD inválido")
    if pres is None or pres <= 0:
        motivos.append("presupuesto cero o inválido")

    fila = {
        "id": item["id"],
        "concepto": item["concepto"],
        "cantidad": item["cantidad"],
        "unitario_usd": item["unitario_usd"],
        "presupuesto_mxn": item["presupuesto_mxn"],
        "subtotal_usd": None,
        "estimado_mxn": None,
        "diferencia_mxn": None,
        "pct_sobre_presupuesto": None,
        "estado": "REVISAR",
        "motivo": "; ".join(motivos),
    }

    if cant is not None and uni is not None and cant > 0 and uni > 0:
        sub = cant * uni
        fila["subtotal_usd"] = float(r2(sub))
        fila["estimado_mxn"] = float(r2(sub * tc))

    if motivos:
        return fila

    est = r2(cant * uni * tc)
    dif = est - pres
    fila["diferencia_mxn"] = float(dif)
    fila["pct_sobre_presupuesto"] = float(r2(dif / pres * 100))
    fila["estado"] = "EXCEDE" if dif > 0 else ("IGUAL" if dif == 0 else "DENTRO")
    return fila


def evaluar_cartera(items, tc):
    return [evaluar_partida(i, tc) for i in items]


def resumir(filas):
    ev = [f for f in filas if f["estado"] != "REVISAR"]
    total_est = sum((Decimal(str(f["estimado_mxn"])) for f in ev), Decimal(0))
    total_pres = sum((a_decimal(f["presupuesto_mxn"]) for f in ev), Decimal(0))
    exc = [f["id"] for f in filas if f["estado"] == "EXCEDE"]
    rev = [f["id"] for f in filas if f["estado"] == "REVISAR"]
    parcial = len(rev) > 0
    etiqueta = "PARCIAL" if parcial else "COMPLETO"
    return {
        "n_total": len(filas),
        "n_evaluadas": len(ev),
        "excedidas": exc,
        "no_evaluables": rev,
        "total_estimado_mxn": float(total_est),
        "suma_presupuestada_mxn": float(total_pres),
        "diferencia_mxn": float(total_est - total_pres),
        "parcial": parcial,
        "tipo_total": f"{etiqueta} ({len(ev)} de {len(filas)} partidas)",
    }


def elegir_historicos(validos, fecha_ref, cfg, run):
    """3 observaciones reales del conjunto descargado (distintas a la de referencia)."""
    manual = cfg.get("escenarios_fechas") or []
    pool = [
        (str(f), v)
        for f, v in zip(validos["fecha"], validos["valor"])
        if str(f) != fecha_ref
    ]
    if manual:
        sel = [p for p in pool if p[0] in manual]
    else:
        n = len(pool)
        idx = sorted(set([0, n // 2, n - 1])) if n else []
        sel = [pool[i] for i in idx]

    if len(sel) < 3:
        incidencia(
            run,
            "ESCENARIOS",
            f"Solo hay {len(sel)} observaciones históricas disponibles (se piden 3)",
        )
    return sel


def ejecutar(run, cfg):
    exigir_etapa_previa(run)
    ref = json.loads(ruta("intercambio", "referencia.json").read_text(encoding="utf-8"))
    serie = pd.read_csv(ruta("intercambio", "serie_validada.csv"))
    validos = serie[serie["estado"] == "valido"]
    tc = Decimal(ref["tipo_cambio"])

    items = leer_cartera(ruta(cfg["rutas"]["cartera"]))
    filas = evaluar_cartera(items, tc)
    resumen = resumir(filas)
    resumen.update(
        {
            "run_id": run["run_id"],
            "fecha_referencia": ref["fecha_referencia"],
            "tipo_cambio": ref["tipo_cambio"],
            "antiguedad_dias": ref["antiguedad_dias"],
            "fecha_consulta": run["inicio"],
            "fuente": run["fuente"],
            "modo": run["modo"],
        }
    )

    for f in filas:
        if f["estado"] == "REVISAR":
            incidencia(
                run,
                "PARTIDA_NO_EVALUABLE",
                f"{f['id']} {f['concepto']}: {f['motivo']}",
                accion="Total marcado como parcial",
            )

    pd.DataFrame(filas).to_csv(ruta("intercambio", "evaluacion.csv"), index=False)

    esc = []
    for k, (fecha, valor) in enumerate(
        elegir_historicos(validos, ref["fecha_referencia"], cfg, run), 1
    ):
        esc.append((f"Histórico {k}", "historico_real", fecha, Decimal(str(valor))))
    for v in cfg.get("escenarios_prueba", []):
        esc.append((f"Prueba {v:.2f}", "ejemplo_ficticio", "", Decimal(str(v))))

    filas_esc = []
    for nombre, tipo, fecha, t in esc:
        fs = evaluar_cartera(items, t)
        rs = resumir(fs)
        for f in fs:
            filas_esc.append(
                {
                    "escenario": nombre,
                    "tipo": tipo,
                    "fecha_dato": fecha,
                    "tipo_cambio": float(t),
                    "id": f["id"],
                    "estimado_mxn": f["estimado_mxn"],
                    "presupuesto_mxn": f["presupuesto_mxn"],
                    "diferencia_mxn": f["diferencia_mxn"],
                    "estado": f["estado"],
                }
            )
        filas_esc.append(
            {
                "escenario": nombre,
                "tipo": tipo,
                "fecha_dato": fecha,
                "tipo_cambio": float(t),
                "id": "TOTAL",
                "estimado_mxn": rs["total_estimado_mxn"],
                "presupuesto_mxn": rs["suma_presupuestada_mxn"],
                "diferencia_mxn": rs["diferencia_mxn"],
                "estado": f"{len(rs['excedidas'])} excedidas; {rs['tipo_total']}",
            }
        )

    pd.DataFrame(filas_esc).to_csv(ruta("intercambio", "escenarios.csv"), index=False)
    ruta("intercambio", "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    estado = (
        "RESPALDO"
        if run["modo"] == "respaldo"
        else ("PARCIAL" if resumen["parcial"] else "OK")
    )
    escribir_estado(
        run,
        "evaluacion",
        estado,
        f"{resumen['tipo_total']}; excedidas={len(resumen['excedidas'])}",
        "intercambio/evaluacion.csv",
    )
    return True
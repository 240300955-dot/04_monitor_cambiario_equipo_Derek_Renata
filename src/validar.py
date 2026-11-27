"""Etapa 2: distingue valor válido / no disponible / serie vacía; elige el último dato <= corte."""
import json
from datetime import datetime
import pandas as pd
from comun import ruta, a_decimal, incidencia, escribir_estado, fecha_corte


def clasificar(dato):
    """Devuelve (valor_float | None, estado). Un marcador de ausencia NUNCA se vuelve 0."""
    d = a_decimal(dato)
    if d is None:
        return None, "no_disponible"
    if d <= 0:
        return None, "invalido"
    return float(d), "valido"


def _parsear_fecha_dato(txt):
    s = str(txt).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Formato de fecha no reconocido: {s}")


def ejecutar(run, cfg):
    raw = json.loads(
        ruta("intercambio", "respuesta_actual.json").read_text(encoding="utf-8")
    )
    corte = fecha_corte(cfg)
    datos = raw["bmx"]["series"][0].get("datos") or []
    if not datos:
        incidencia(
            run,
            "SERIE_VACIA",
            "La serie no trae observaciones",
            evidencia=run.get("evidencia_fuente", ""),
        )
        escribir_estado(run, "validacion", "ERROR", "Serie vacía")
        return False

    filas = []
    for d in datos:
        try:
            fecha = _parsear_fecha_dato(d["fecha"])
        except (KeyError, ValueError):
            incidencia(run, "FECHA_INVALIDA", f"Fila con fecha ilegible: {d}")
            continue
        valor, estado = clasificar(d.get("dato"))
        filas.append(
            {
                "serie": cfg["serie"],
                "fecha": fecha,
                "valor": valor,
                "estado": estado,
                "crudo": d.get("dato"),
            }
        )

    if not filas:
        escribir_estado(run, "validacion", "ERROR", "Ninguna fila legible")
        return False

    df = pd.DataFrame(filas)
    dup = df[df.duplicated(["serie", "fecha"], keep=False)]
    for f, g in dup.groupby("fecha"):
        if g["valor"].nunique(dropna=False) > 1:
            incidencia(
                run,
                "DUPLICADO_CONFLICTO",
                f"Fecha {f} aparece con valores distintos; se conserva el primero",
            )
    df = df.drop_duplicates(["serie", "fecha"], keep="first").sort_values("fecha")

    futuras = df[df["fecha"] > corte]
    if len(futuras):
        incidencia(
            run,
            "FILAS_POSTERIORES",
            f"{len(futuras)} filas posteriores al corte {corte}; se excluyen",
        )
    df = df[df["fecha"] <= corte]

    validos = df[df["estado"] == "valido"]
    if validos.empty:
        incidencia(run, "SIN_DATO", f"No hay dato válido <= {corte}")
        escribir_estado(run, "validacion", "ERROR", "Sin dato válido")
        return False

    if len(validos) < cfg["observaciones"]:
        incidencia(
            run,
            "COBERTURA_SERIE",
            f"Solo {len(validos)} observaciones válidas (se pedían {cfg['observaciones']})",
            accion="Ampliar dias_atras en config",
        )

    ult = validos.iloc[-1]
    antig = (corte - ult["fecha"]).days
    if antig > cfg["max_antiguedad_dias"]:
        incidencia(
            run,
            "DATO_ANTIGUO",
            f"Último dato publicado {ult['fecha']} con {antig} días de antigüedad",
        )
    elif antig > 0:
        print(
            f"  Último dato {ult['fecha']} (antigüedad {antig} d): normal en fin de semana o día sin publicación"
        )

    df.to_csv(ruta("intercambio", "serie_validada.csv"), index=False)
    ref = {
        "fecha_referencia": str(ult["fecha"]),
        "tipo_cambio": str(ult["valor"]),
        "antiguedad_dias": antig,
        "fecha_corte": str(corte),
        "n_validas": int(len(validos)),
    }
    ruta("intercambio", "referencia.json").write_text(
        json.dumps(ref, indent=2), encoding="utf-8"
    )
    estado = "RESPALDO" if run["modo"] == "respaldo" else "OK"
    escribir_estado(
        run,
        "validacion",
        estado,
        f"ref {ref['fecha_referencia']} = {ref['tipo_cambio']}",
        "intercambio/serie_validada.csv",
    )
    return True
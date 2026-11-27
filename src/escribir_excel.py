"""Etapa 4: escribe el libro .xlsx con historial sin duplicados."""
import json
import pandas as pd
from datetime import date
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from comun import ruta, incidencia, escribir_estado, leer_estado, exigir_etapa_previa

HOJAS = {
    "Cartera": ["ID", "Concepto", "Cantidad", "Unitario USD", "Presupuesto MXN"],
    "Serie": [
        "Serie",
        "Fecha del dato",
        "MXN por USD (FIX)",
        "Estado",
        "Fuente",
        "Ejecución (la vez)",
        "Fecha/hora de consulta",
        "Evidencia",
        "Valor revisado",
    ],
    "Evaluación": [
        "Ejecución",
        "Fecha/hora de consulta",
        "Fecha de referencia",
        "Tipo usado",
        "Antigüedad (días)",
        "ID",
        "Concepto",
        "Cantidad",
        "Unitario USD",
        "Subtotal USD",
        "Estimado MXN",
        "Presupuesto MXN",
        "Diferencia MXN",
        "% sobre presupuesto",
        "Estado",
        "Motivo",
        "Fuente",
        "Evidencia",
    ],
    "Escenarios": [
        "Ejecución",
        "Escenario",
        "Tipo",
        "Fecha del dato",
        "Tipo de cambio",
        "ID",
        "Estimado MXN",
        "Presupuesto MXN",
        "Diferencia MXN",
        "Estado",
    ],
    "Incidencias": ["Ejecución", "Fecha/hora", "Tipo", "Descripción", "Evidencia", "Acción"],
    "Ejecuciones": [
        "Ejecución",
        "Inicio (con zona)",
        "Modo",
        "Fuente",
        "Fecha de referencia",
        "Tipo usado",
        "Antigüedad (días)",
        "Total estimado MXN",
        "Suma presupuestada MXN",
        "Diferencia MXN",
        "Partidas excedidas",
        "No evaluables",
        "Tipo de total",
        "Obs. nuevas en Serie",
        "Obs. ya existentes",
        "Revisiones de valor",
        "Estado",
        "Verificación web",
    ],
}

HDR = PatternFill("solid", fgColor="1F4E78")


def _abrir(path):
    if path.exists():
        wb = load_workbook(path)
    else:
        wb = Workbook()
        wb.remove(wb.active)

    for nombre, cols in HOJAS.items():
        if nombre not in wb.sheetnames:
            ws = wb.create_sheet(nombre)
            ws.append(cols)
            for c in ws[1]:
                c.font = Font(name="Arial", bold=True, color="FFFFFF")
                c.fill = HDR
                c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "A2"
            for i, c in enumerate(cols, 1):
                ws.column_dimensions[get_column_letter(i)].width = max(
                    14, min(40, len(c) + 4)
                )
    return wb


def _num(x):
    """Convierte texto numérico a número; deja el texto tal cual si es inválido (ej. 'abc')."""
    if x is None or (isinstance(x, float) and pd.isna(x)) or x == "":
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def ejecutar(run, cfg):
    exigir_etapa_previa(run)
    path = ruta(cfg["rutas"]["excel"])
    path.parent.mkdir(exist_ok=True)
    wb = _abrir(path)

    resumen = json.loads(ruta("intercambio", "resumen.json").read_text(encoding="utf-8"))
    ev = pd.read_csv(ruta("intercambio", "evaluacion.csv"), dtype=object)
    esc = pd.read_csv(ruta("intercambio", "escenarios.csv"), dtype=object)
    serie = pd.read_csv(ruta("intercambio", "serie_validada.csv"), dtype=object)

    ws = wb["Ejecuciones"]
    if any(r[0].value == run["run_id"] for r in ws.iter_rows(min_row=2)):
        incidencia(
            run, "IMPORTACION_REPETIDA", "Este run_id ya estaba en el libro; no se duplica"
        )
        escribir_estado(run, "excel", "OK", "ya importado")
        return True

    # Cartera (insumo: se refresca completa)
    wc = wb["Cartera"]
    wc.delete_rows(2, wc.max_row)
    for it in ev.itertuples():
        wc.append(
            [
                it.id,
                it.concepto,
                _num(it.cantidad),
                _num(it.unitario_usd),
                _num(it.presupuesto_mxn),
            ]
        )

    # Serie: clave (serie, fecha). Sin duplicados; revisiones registradas, nunca sobrescritas.
    wsr = wb["Serie"]
    existentes = {}
    for r in wsr.iter_rows(min_row=2):
        f = r[1].value
        f = f.date().isoformat() if hasattr(f, "date") else str(f)
        existentes[(r[0].value, f)] = r

    nuevas = repetidas = revisadas = 0
    for s in serie.itertuples():
        clave = (s.serie, str(s.fecha))
        valor = None if pd.isna(s.valor) else float(s.valor)
        if clave not in existentes:
            wsr.append(
                [
                    s.serie,
                    date.fromisoformat(str(s.fecha)),
                    valor,
                    s.estado,
                    run["fuente"],
                    run["run_id"],
                    run["inicio"],
                    run.get("evidencia_fuente", ""),
                    None,
                ]
            )
            wsr.cell(row=wsr.max_row, column=2).number_format = "yyyy-mm-dd"
            nuevas += 1
        else:
            fila = existentes[clave]
            viejo = fila[2].value
            if (viejo is None) != (valor is None) or (
                viejo is not None and abs(float(viejo) - valor) > 1e-9
            ):
                fila[8].value = valor
                revisadas += 1
                incidencia(
                    run,
                    "REVISION_OFICIAL",
                    f"{s.serie} {s.fecha}: guardado={viejo}, nuevo={valor}",
                    evidencia=run.get("evidencia_fuente", ""),
                    accion="Valor original conservado; revisión en columna 'Valor revisado'",
                )
            else:
                repetidas += 1

    # Evaluación y escenarios: un bloque por ejecución (trazabilidad por run_id)
    we = wb["Evaluación"]
    for f in ev.itertuples():
        we.append(
            [
                run["run_id"],
                run["inicio"],
                resumen["fecha_referencia"],
                float(resumen["tipo_cambio"]),
                resumen["antiguedad_dias"],
                f.id,
                f.concepto,
                _num(f.cantidad),
                _num(f.unitario_usd),
                _num(f.subtotal_usd),
                _num(f.estimado_mxn),
                _num(f.presupuesto_mxn),
                _num(f.diferencia_mxn),
                _num(f.pct_sobre_presupuesto),
                f.estado,
                "" if pd.isna(f.motivo) else f.motivo,
                run["fuente"],
                run.get("evidencia_fuente", ""),
            ]
        )

    wes = wb["Escenarios"]
    for e in esc.itertuples():
        wes.append(
            [
                run["run_id"],
                e.escenario,
                e.tipo,
                None if pd.isna(e.fecha_dato) else e.fecha_dato,
                float(e.tipo_cambio),
                e.id,
                _num(e.estimado_mxn),
                _num(e.presupuesto_mxn),
                _num(e.diferencia_mxn),
                e.estado,
            ]
        )

    wi = wb["Incidencias"]
    for i in run["incidencias"]:
        wi.append(
            [
                run["run_id"],
                i["fecha_hora"],
                i["tipo"],
                i["descripcion"],
                i["evidencia"],
                i["accion"],
            ]
        )

    ws.append(
        [
            run["run_id"],
            run["inicio"],
            run["modo"],
            run["fuente"],
            resumen["fecha_referencia"],
            float(resumen["tipo_cambio"]),
            resumen["antiguedad_dias"],
            resumen["total_estimado_mxn"],
            resumen["suma_presupuestada_mxn"],
            resumen["diferencia_mxn"],
            ", ".join(resumen["excedidas"]),
            ", ".join(resumen["no_evaluables"]),
            resumen["tipo_total"],
            nuevas,
            repetidas,
            revisadas,
            leer_estado().get("estado", ""),
            "pendiente",
        ]
    )

    try:
        wb.save(path)
    except PermissionError:
        incidencia(
            run,
            "FALLO_TECNICO",
            "No se pudo guardar el Excel (¿está abierto?)",
            accion="Cerrar Excel y repetir",
        )
        escribir_estado(run, "excel", "ERROR", "Excel bloqueado")
        return False

    resumen["obs_nuevas"], resumen["obs_existentes"], resumen["revisiones"] = (
        nuevas,
        repetidas,
        revisadas,
    )
    ruta("intercambio", "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    prev = leer_estado().get("estado", "OK")
    escribir_estado(
        run,
        "excel",
        prev,
        f"Serie: {nuevas} nuevas, {repetidas} repetidas, {revisadas} revisadas",
        cfg["rutas"]["excel"],
    )
    return True


def actualizar_verificacion(run_id, texto, cfg):
    """Escribe el resultado de Playwright en la fila de la ejecución."""
    path = ruta(cfg["rutas"]["excel"])
    wb = load_workbook(path)
    for r in wb["Ejecuciones"].iter_rows(min_row=2):
        if r[0].value == run_id:
            r[17].value = texto
    wb.save(path)
"""Etapa 6: prepara asunto, cuerpo y bandera de adjunto para que PAD envíe el correo."""
import json
from comun import ruta, leer_estado, escribir_estado, cargar_run, cargar_config


def ejecutar(run, cfg):
    est = leer_estado()
    ok_run = est.get("run_id") == run["run_id"]
    resumen = {}
    p = ruta("intercambio", "resumen.json")
    if p.exists():
        resumen = json.loads(p.read_text(encoding="utf-8"))
        if resumen.get("run_id") != run["run_id"]:
            resumen = {}

    ver = {}
    pv = ruta("intercambio", "verificacion.json")
    if pv.exists():
        ver = json.loads(pv.read_text(encoding="utf-8"))
        if ver.get("run_id") != run["run_id"]:
            ver = {}

    fallo = (not ok_run) or est.get("estado") == "ERROR" or not resumen
    respaldo = run["modo"] == "respaldo"

    if fallo:
        asunto = f"[Monitor cambiario] FALLO en la ejecución {run['run_id']} — tipo de cambio NO actualizado"
        cuerpo = (
            f"La ejecución {run['run_id']} (consulta: {run['inicio']}) falló en la etapa "
            f"'{est.get('etapa')}'.\n"
            f"Detalle: {est.get('detalle')}\n\n"
            f"No se afirma que el tipo de cambio se haya actualizado. "
            f"No se adjunta Excel como evaluación nueva.\n"
        )
        adjuntar = "NO"
    else:
        lines = [
            "Evaluación de cartera ficticia (solo importes de artículos: sin envío, comisiones ni impuestos).",
            f"Ejecución: {run['run_id']}",
            f"Fecha/hora de consulta: {run['inicio']} ({run['zona']})",
            f"Fecha de referencia (fecha del dato FIX): {resumen['fecha_referencia']}"
            f" (antigüedad: {resumen['antiguedad_dias']} días)",
            f"Fuente: {run['fuente']}",
            f"Tipo de cambio usado: {resumen['tipo_cambio']} MXN/USD",
            f"Tipo de total: {resumen['tipo_total']}",
            f"Total estimado: {resumen['total_estimado_mxn']:,.2f} MXN",
            f"Suma presupuestada: {resumen['suma_presupuestada_mxn']:,.2f} MXN",
            f"Diferencia: {resumen['diferencia_mxn']:,.2f} MXN",
            f"Partidas excedidas ({len(resumen['excedidas'])}): {', '.join(resumen['excedidas']) or 'ninguna'}",
            f"No evaluables (revisión): {', '.join(resumen['no_evaluables']) or 'ninguna'}",
        ]
        if resumen["parcial"]:
            lines.append(
                f"AVISO: los totales son PARCIALES; cobertura {resumen['n_evaluadas']} de "
                f"{resumen['n_total']} partidas."
            )
        if respaldo:
            lines.append("AVISO: se usó una muestra de RESPALDO; no es una consulta actual.")
        lines.append(f"Verificación web (Playwright): {ver.get('resumen', 'no ejecutada')}")
        lines.append(
            "Excel adjunto: salida/Monitor_Cambiario.xlsx (hojas Evaluación, Serie, Escenarios, "
            "Incidencias, Ejecuciones)."
        )
        asunto = (
            f"[Monitor cambiario] {resumen['tipo_total']} — {len(resumen['excedidas'])} excedidas — "
            f"ejecución {run['run_id']}"
        )
        cuerpo = "\n".join(lines) + "\n"
        adjuntar = "NO" if respaldo else "SI"

    ruta("intercambio", "correo_asunto.txt").write_text(asunto, encoding="utf-8")
    ruta("intercambio", "correo_cuerpo.txt").write_text(cuerpo, encoding="utf-8")
    ruta("intercambio", "correo_adjuntar.txt").write_text(adjuntar, encoding="utf-8")

    escribir_estado(
        run,
        "reporte",
        "ERROR" if fallo else est.get("estado", "OK"),
        f"adjuntar={adjuntar}",
        "intercambio/correo_cuerpo.txt",
    )
    print("\n" + asunto + "\n" + cuerpo)
    return True


if __name__ == "__main__":
    ejecutar(cargar_run(), cargar_config())
"""Etapa 1: consulta la serie SF43718 (FIX) y guarda la respuesta cruda como respaldo."""
import json
import os
import time
from datetime import timedelta
import requests
from dotenv import load_dotenv
from comun import ruta, RAIZ, incidencia, guardar_run, escribir_estado, fecha_corte

load_dotenv(ruta(".env"))


def _pedir_api(cfg, ini, fin, run):
    token = os.getenv("BMX_TOKEN", "")
    if not token:
        incidencia(
            run,
            "FALLO_TECNICO",
            "No hay BMX_TOKEN en .env",
            accion="Crear .env con el token",
        )
        return None
    url = f"{cfg['api_base']}/{cfg['serie']}/datos/{ini}/{fin}"
    headers = {"Bmx-Token": token, "Accept": "application/json"}
    for intento in range(1, cfg["reintentos"] + 1):
        try:
            r = requests.get(url, headers=headers, timeout=cfg["timeout_seg"])
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"  intento {intento}/{cfg['reintentos']} falló: {type(e).__name__}")
            if intento < cfg["reintentos"]:
                time.sleep(2 * intento)
            else:
                incidencia(
                    run,
                    "FALLO_TECNICO",
                    f"Sin respuesta de Banxico tras {intento} intentos: {type(e).__name__}",
                    accion="No se afirma actualización del tipo de cambio",
                )
                return None


def ejecutar(run, cfg):
    corte = fecha_corte(cfg)
    ini = corte - timedelta(days=cfg["dias_atras"])
    modo = run["modo"]

    if modo == "simulado":
        raw = json.loads(ruta(cfg["rutas"]["simulada"]).read_text(encoding="utf-8"))
        run["fuente"] = "SIMULADO (archivo local de pruebas)"
        origen = cfg["rutas"]["simulada"]
    elif modo == "respaldo":
        archivos = sorted(
            a
            for a in ruta("respaldo").glob("*_run*.json")
            if not a.name.endswith(".meta.json")
        )
        if not archivos:
            escribir_estado(run, "consulta", "ERROR", "No hay muestra de respaldo")
            return False
        origen = str(archivos[-1].relative_to(RAIZ))
        raw = json.loads(archivos[-1].read_text(encoding="utf-8"))
        run["fuente"] = f"RESPALDO ({archivos[-1].name}); NO es una consulta actual"
        incidencia(
            run,
            "RESPALDO",
            f"Se usa muestra guardada {archivos[-1].name}",
            accion="No presentar como consulta actual",
        )
    else:
        raw = _pedir_api(cfg, ini, corte, run)
        run["fuente"] = f"API Banxico SIE ({cfg['api_base']}/{cfg['serie']})"
        origen = ""
        if raw is None:
            guardar_run(run)
            escribir_estado(
                run, "consulta", "ERROR", "Falla de consulta; no se actualizó el tipo de cambio"
            )
            return False

    guardar_run(run)
    try:
        s = raw["bmx"]["series"][0]
    except (KeyError, IndexError, TypeError):
        incidencia(run, "SERIE_VACIA", "La respuesta no trae series", evidencia=origen)
        escribir_estado(run, "consulta", "ERROR", "Respuesta sin series")
        return False

    if s.get("idSerie") and s["idSerie"] != cfg["serie"] and modo != "simulado":
        incidencia(
            run, "METADATOS", f"idSerie={s['idSerie']} no coincide con {cfg['serie']}"
        )
        escribir_estado(run, "consulta", "ERROR", "Serie equivocada")
        return False

    titulo = s.get("titulo", "")
    if (
        titulo
        and "fix" not in titulo.lower()
        and "determinaci" not in titulo.lower()
        and modo != "simulado"
    ):
        incidencia(
            run,
            "METADATOS",
            f"Título inesperado: {titulo}",
            accion="Revisar que sea FIX y no fecha de liquidación",
        )
    run["titulo_serie"] = titulo

    if modo == "real":
        nombre = f"{cfg['serie']}_{ini}_{corte}_run{run['run_id']}.json"
        p = ruta("respaldo", nombre)
        p.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        meta = {
            "serie": cfg["serie"],
            "desde": str(ini),
            "hasta": str(corte),
            "run_id": run["run_id"],
            "consulta": run["inicio"],
            "zona": run["zona"],
            "url": f"{cfg['api_base']}/{cfg['serie']}/datos/{ini}/{corte}",
        }
        ruta("respaldo", nombre.replace(".json", ".meta.json")).write_text(
            json.dumps(meta, indent=2), encoding="utf-8"
        )
        origen = str(p.relative_to(RAIZ))

    run["evidencia_fuente"] = origen
    guardar_run(run)
    ruta("intercambio", "respuesta_actual.json").write_text(
        json.dumps(raw, ensure_ascii=False), encoding="utf-8"
    )
    escribir_estado(
        run,
        "consulta",
        "RESPALDO" if modo == "respaldo" else "OK",
        f"fuente: {run['fuente']}",
        origen,
    )
    return True
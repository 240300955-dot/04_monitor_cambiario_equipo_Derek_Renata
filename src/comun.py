"""Utilidades compartidas por todas las etapas."""
import json
import re
import unicodedata
from datetime import datetime, date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
D2 = Decimal("0.01")


def ruta(*partes):
    return RAIZ.joinpath(*partes)


def cargar_config():
    return json.loads(ruta("config", "config.json").read_text(encoding="utf-8"))


def ahora(cfg):
    return datetime.now(ZoneInfo(cfg["zona_horaria"]))


def fecha_corte(cfg):
    v = str(cfg.get("fecha_corte", "hoy")).strip().lower()
    if v == "hoy":
        return ahora(cfg).date()
    return date.fromisoformat(v)


def nuevo_run(cfg, modo):
    t = ahora(cfg)
    run = {
        "run_id": t.strftime("%Y%m%d-%H%M%S"),
        "inicio": t.isoformat(timespec="seconds"),
        "zona": cfg["zona_horaria"],
        "modo": modo,
        "fuente": "",
        "incidencias": [],
    }
    guardar_run(run)
    return run


def guardar_run(run):
    ruta("intercambio", "run.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def cargar_run():
    p = ruta("intercambio", "run.json")
    if not p.exists():
        raise SystemExit("No hay run.json: primero ejecuta src/main.py")
    return json.loads(p.read_text(encoding="utf-8"))


def incidencia(run, tipo, descripcion, evidencia="", accion=""):
    t = datetime.now(ZoneInfo(run["zona"])).isoformat(timespec="seconds")
    run["incidencias"].append(
        {
            "fecha_hora": t,
            "tipo": tipo,
            "descripcion": descripcion,
            "evidencia": evidencia,
            "accion": accion,
        }
    )
    guardar_run(run)
    print(f"  [INCIDENCIA] {tipo}: {descripcion}")


def escribir_estado(run, etapa, estado, detalle="", archivo=""):
    """Nota que lee PAD: OK | PARCIAL | ERROR | RESPALDO."""
    t = datetime.now(ZoneInfo(run["zona"])).isoformat(timespec="seconds")
    nota = {
        "run_id": run["run_id"],
        "etapa": etapa,
        "estado": estado,
        "timestamp": t,
        "archivo": archivo,
        "detalle": detalle,
    }
    ruta("intercambio", "estado.json").write_text(
        json.dumps(nota, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with open(ruta("intercambio", "bitacora.log"), "a", encoding="utf-8") as f:
        f.write(f"{t} | {run['run_id']} | {etapa} | {estado} | {detalle}\n")
    print(f"[{etapa}] {estado} — {detalle}")


def leer_estado():
    p = ruta("intercambio", "estado.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def exigir_etapa_previa(run):
    """Corta si la etapa anterior falló o es de otra ejecución."""
    est = leer_estado()
    if est.get("run_id") != run["run_id"] or est.get("estado") == "ERROR":
        raise SystemExit("Etapa previa fallida o de otra ejecución: se detiene.")


def a_decimal(x):
    try:
        if x is None:
            return None
        s = str(x).strip().replace("$", "").replace(",", "")
        if s == "" or s.lower() in ("nan", "none", "n/e", "nd", "n/d", "-"):
            return None
        d = Decimal(s)
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


def r2(d):
    return d.quantize(D2, rounding=ROUND_HALF_UP)


def norm(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", t.lower())
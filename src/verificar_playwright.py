"""Etapa 5: Playwright verifica en la web de Banxico (cuadro CF102) al menos 3 valores/fechas.
NO resuelve CAPTCHA: si aparece, pide intervención humana y marca NO_VERIFICADO."""
import json
import re
import pandas as pd
from comun import (
    ruta,
    a_decimal,
    incidencia,
    escribir_estado,
    leer_estado,
    exigir_etapa_previa,
    cargar_config,
    cargar_run,
)

FECHA_RE = re.compile(r"(\d{2})/(\d{2})/(\d{4})|(\d{4})-(\d{2})-(\d{2})")


def parsear_fecha(txt):
    m = FECHA_RE.search(txt or "")
    if not m:
        return None
    if m.group(1):
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return f"{m.group(4)}-{m.group(5)}-{m.group(6)}"


def parsear_numero(txt):
    d = a_decimal(re.sub(r"[^\d.,\-]", "", txt or ""))
    return float(d) if d is not None else None


def detectar_col_fix(filas):
    """Busca el encabezado que contiene 'FIX' (y no 'liquid') para pruebas unitarias."""
    for fila in filas[:15]:
        for i, celda in enumerate(fila):
            c = celda.lower()
            if "fix" in c and "liquid" not in c:
                return i
    return None


def extraer_fix(filas, fechas, col_fecha=0, col_fix="auto"):
    """Función pura (se prueba sin navegador). Devuelve ({fecha_iso: valor_web | None}, indice_col)."""
    idx = detectar_col_fix(filas) if col_fix == "auto" else int(col_fix)
    out = {f: None for f in fechas}

    if idx is not None and idx != col_fecha:
        for fila in filas:
            if len(fila) <= max(col_fecha, idx):
                continue
            f = parsear_fecha(fila[col_fecha])
            if f in out:
                out[f] = parsear_numero(fila[idx])

    return out, idx


def preparar_pagina(page, cfg, fechas):
    """Pasos grabados con playwright codegen en el cuadro CF102."""
    page.get_by_role("button", name="Mostrar gráfica de la serie Fecha de determinación (FIX)").click()
    frame = page.locator('iframe[title="Gráfica de serie"]').content_frame
    frame.get_by_role("button", name=re.compile(r"Mostrar datos", re.I)).click()
    frame.locator("#contenedor").wait_for(state="visible")
    page.wait_for_timeout(1000)


def ejecutar(run, cfg):
    exigir_etapa_previa(run)
    serie = pd.read_csv(ruta("intercambio", "serie_validada.csv"))
    validos = serie[serie["estado"] == "valido"].tail(cfg["web"]["fechas_a_verificar"])
    fechas = [str(f) for f in validos["fecha"]]
    api = dict(zip(fechas, [float(v) for v in validos["valor"]]))

    from playwright.sync_api import sync_playwright

    filas, web_iframe, captura = [], {}, f"evidencias/cf102_{run['run_id']}.png"
    with sync_playwright() as p:
        nav = None
        try:
            nav = p.chromium.launch(headless=cfg["web"].get("headless", False))
            page = nav.new_page()
            page.set_default_timeout(cfg["web"]["timeout_ms"])
            page.goto(cfg["web"]["url"], wait_until="domcontentloaded")
            if "captcha" in page.content().lower():
                incidencia(
                    run,
                    "WEB_CAPTCHA",
                    "La página pide código de seguridad; requiere intervención humana (no se automatiza)",
                )
                input(">> Resuelve el código a mano en el navegador y pulsa ENTER aquí... ")

            preparar_pagina(page, cfg, fechas)

            # Extraer fechas y valores directamente desde el iframe de la Gráfica
            frame = page.locator('iframe[title="Gráfica de serie"]').content_frame
            texto_iframe = frame.locator("body").inner_text()
            for m in re.finditer(r"(\d{2}/\d{2}/\d{4})\s+(\d+\.\d+)", texto_iframe):
                f_iso = parsear_fecha(m.group(1))
                if f_iso in fechas:
                    val = parsear_numero(m.group(2))
                    if val is not None:
                        web_iframe[f_iso] = val

            filas = frame.locator("table tr").evaluate_all(
                "trs => trs.map(tr => Array.from(tr.querySelectorAll('th, td')).map(c => c.innerText.trim()))"
            )
            page.screenshot(path=str(ruta(captura)), full_page=True)
        except Exception as e:
            incidencia(
                run,
                "FALLO_TECNICO",
                f"Playwright no pudo leer la web: {type(e).__name__}: {e}"[:300],
                accion="Verificación marcada como NO_VERIFICADO",
            )
        finally:
            if nav:
                nav.close()

    if web_iframe:
        web = {f: web_iframe.get(f) for f in fechas}
        idx = "FIX (CF102 / SF43718)"
    else:
        web, idx = extraer_fix(filas, fechas, cfg["web"]["col_fecha"], cfg["web"]["col_fix"])

    detalle, coinciden = [], 0
    for f in fechas:
        w, a = web.get(f), api[f]
        ok = w is not None and abs(w - a) < 0.00015
        coinciden += ok
        detalle.append({"fecha": f, "api": a, "web": w, "coincide": bool(ok)})
        if w is None:
            incidencia(run, "NO_VERIFICADO", f"No se encontró {f} en la web", evidencia=captura)
        elif not ok:
            incidencia(run, "DISCREPANCIA", f"{f}: API={a} vs web={w}", evidencia=captura)

    n = len(fechas)
    texto = f"{coinciden} de {n} coinciden (columna FIX #{idx})" if n else "sin fechas"
    ver = {
        "run_id": run["run_id"],
        "coinciden": coinciden,
        "total": n,
        "detalle": detalle,
        "captura": captura if (filas or web_iframe) else "",
        "resumen": texto,
    }
    ruta("intercambio", "verificacion.json").write_text(
        json.dumps(ver, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    import escribir_excel

    escribir_excel.actualizar_verificacion(run["run_id"], texto, cfg)
    _anexar_incidencias(run, cfg)

    estado = "OK" if n and coinciden == n else "PARCIAL"
    escribir_estado(
        run,
        "verificacion_web",
        estado if leer_estado().get("estado") != "ERROR" else "ERROR",
        texto,
        captura,
    )
    return True


def _anexar_incidencias(run, cfg):
    from openpyxl import load_workbook

    p = ruta(cfg["rutas"]["excel"])
    wb = load_workbook(p)
    wi = wb["Incidencias"]
    ya = {(r[0].value, r[1].value, r[2].value) for r in wi.iter_rows(min_row=2)}
    for i in run["incidencias"]:
        if (run["run_id"], i["fecha_hora"], i["tipo"]) not in ya:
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
    wb.save(p)


if __name__ == "__main__":
    ejecutar(cargar_run(), cargar_config())
"""Orquestador de las etapas Python. Uso:
  python src/main.py --modo real       (consulta API de Banxico)
  python src/main.py --modo simulado   (archivo local de pruebas)
  python src/main.py --modo respaldo   (muestra guardada; se etiqueta como RESPALDO)
Código de salida: 0 terminó; 1 error (PAD NO debe enviar Excel nuevo)."""
import argparse
import sys
import comun
import consulta_banxico
import validar
import evaluar
import escribir_excel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", choices=["real", "simulado", "respaldo"], default="real")
    ap.add_argument("--corte", help="fecha de corte AAAA-MM-DD (sobrescribe config)")
    a = ap.parse_args()

    cfg = comun.cargar_config()
    if a.corte:
        cfg["fecha_corte"] = a.corte

    run = comun.nuevo_run(cfg, a.modo)
    print(f"=== Ejecución {run['run_id']} (modo {a.modo}) ===")

    for etapa in (consulta_banxico, validar, evaluar, escribir_excel):
        try:
            if not etapa.ejecutar(run, cfg):
                print("Se detiene el flujo.")
                _guardar_incidencias(run, cfg)
                sys.exit(1)
        except SystemExit:
            raise
        except Exception as e:
            comun.incidencia(
                run, "FALLO_TECNICO", f"{etapa.__name__}: {type(e).__name__}: {e}"[:300]
            )
            comun.escribir_estado(run, etapa.__name__, "ERROR", str(e)[:200])
            sys.exit(1)

    print("=== Etapas Python terminadas ===")


def _guardar_incidencias(run, cfg):
    """Si falló antes del Excel, deja constancia en el libro (sin presentarla como evaluación)."""
    try:
        from openpyxl import load_workbook

        p = comun.ruta(cfg["rutas"]["excel"])
        if p.exists():
            wb = load_workbook(p)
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
            wb.save(p)
    except Exception:
        pass


if __name__ == "__main__":
    main()
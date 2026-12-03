"""Prueba hacia atrás del tiempo de incendio en la zona forestal del Biobío y Ñuble: qué pronosticaban IFS y AIFS
(ECMWF, archivo en AWS) para las 15 h de Chile (18 UTC) de cada día del verano, con 0, 1, 2 y 3 días de anticipación.

Baja por rango de bytes solo 2t, 2d, 10u y 10v de la corrida de 00 UTC, plazos 18, 42, 66 y 90 h, y guarda el valor del
punto de grilla más cercano a cada punto de puntos.csv. No guarda GRIB.

Uso: python extraer.py --modelo ifs|aifs --desde 2025-12-01 --hasta 2025-12-31 --salida dir
Salida: dir/{MODELO}_{desde}_{hasta}.csv  modelo,run,lead_h,valid,id,t,td,u,v"""
import argparse, csv, datetime as dt, json, os, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "historico"))
from extraer_puntos import ECMWF, get, valores   # noqa: E402

PASOS = [18, 42, 66, 90]          # 15 h de Chile del mismo día y de 1, 2 y 3 días después
PARAMS = ("2t", "2d", "10u", "10v")
PAUSA = 0.15


def puntos():
    return [(r["id"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(os.path.join(AQUI, "puntos.csv"), encoding="utf-8"))]


def rangos(modelo, run, paso):
    base = f"{ECMWF}/{run:%Y%m%d}/{run:%H}z/{modelo}/0p25/oper/{run:%Y%m%d%H}0000-{paso}h-oper-fc"
    idx = get(base + ".index")
    if not idx:
        return {}
    out = {}
    for linea in idx.decode().splitlines():
        try:
            e = json.loads(linea)
        except ValueError:
            continue
        if e.get("param") in PARAMS and e.get("levtype", "sfc") == "sfc":
            off, ln = int(e["_offset"]), int(e["_length"])
            out[e["param"]] = (base + ".grib2", (off, off + ln - 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True, choices=["ifs", "aifs"])
    ap.add_argument("--desde", required=True); ap.add_argument("--hasta", required=True)
    ap.add_argument("--salida", default="salida")
    a = ap.parse_args()
    d0, d1 = dt.date.fromisoformat(a.desde), dt.date.fromisoformat(a.hasta)
    nombre = a.modelo.upper()
    pts = puntos()
    os.makedirs(a.salida, exist_ok=True)
    ruta = os.path.join(a.salida, f"{nombre}_{d0:%Y%m%d}_{d1:%Y%m%d}.csv")
    with open(ruta, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["modelo", "run", "lead_h", "valid", "id", "t", "td", "u", "v"])
        t0 = time.time(); n_ok = n_falta = 0
        dia = d0
        while dia <= d1:
            run = dt.datetime(dia.year, dia.month, dia.day, 0)
            for paso in PASOS:
                r = rangos("aifs-single" if a.modelo == "aifs" else "ifs", run, paso)
                time.sleep(PAUSA)
                if not all(p in r for p in PARAMS):
                    n_falta += 1; print(f"  {run:%Y-%m-%d} +{paso}h: sin datos", flush=True); continue
                campos = {}
                for p, (url, rango) in r.items():
                    datos = get(url, rango); time.sleep(PAUSA)
                    if datos:
                        campos[p] = valores(datos, pts)
                if not all(p in campos for p in PARAMS):
                    n_falta += 1; continue
                valid = run + dt.timedelta(hours=paso)
                for pid, _, _ in pts:
                    w.writerow([nombre, f"{run:%Y-%m-%d %H:%M}", paso, f"{valid:%Y-%m-%d %H:%M}", pid,
                                round(campos["2t"][pid] - 273.15, 2), round(campos["2d"][pid] - 273.15, 2),
                                round(campos["10u"][pid], 2), round(campos["10v"][pid], 2)])
                n_ok += 1
            f.flush()
            print(f"{nombre} {dia}: {n_ok} plazos listos, {n_falta} faltantes, {round(time.time() - t0)} s", flush=True)
            dia += dt.timedelta(days=1)
    print("salida:", ruta)


if __name__ == "__main__":
    main()

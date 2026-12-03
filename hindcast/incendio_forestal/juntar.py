"""Junta lo extraído por extraer.py con lo medido por la DMC a las 15 h de Chile (18 UTC) y cuenta, para cada modelo
y anticipación, cuántas veces el pronóstico marcó tiempo de incendio y cuántas se midió.

Regla 30-30-30, la misma de Escenarios y con sus umbrales publicados, sin ajustar a ningún evento: 30 °C o más,
30 % de humedad o menos y viento de 30 km/h o más a las 15 h. "Condición alta" = dos o más de las tres partes;
"crítica" = las tres. (En Escenarios la condición alta pide además 5 días sin lluvia; aquí no, porque los datos
medidos guardados no traen lluvia. En pleno verano en el Biobío y Ñuble eso casi siempre se cumple.)

Uso: python juntar.py dir_con_csv
Escribe: pares.csv (cada día, punto, modelo y anticipación) y resumen.json (tablas para la página)."""
import glob, json, os, sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
OBS = os.path.join(AQUI, "..", "..", "historico", "data", "dmc_obs")
T_UMB, HR_UMB, V_UMB = 30.0, 30.0, 30.0
DESDE, HASTA = "2025-12-01", "2026-03-15"
EVENTO = ("2026-01-14", "2026-01-19")


def humedad(t, td):
    a, b = 17.625, 243.04
    return 100 * np.exp(a * td / (b + td) - a * t / (b + t))


def partes(t, hr, v):
    return (t >= T_UMB).astype(int) + (hr <= HR_UMB).astype(int) + (v >= V_UMB).astype(int)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "salida"
    fc = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(d, "*.csv"))], ignore_index=True)
    fc["valid"] = pd.to_datetime(fc["valid"])
    fc["fecha"] = fc["valid"].dt.strftime("%Y-%m-%d")
    fc["dias_antes"] = (fc["lead_h"] - 18) // 24
    fc["hr"] = humedad(fc["t"], fc["td"]).clip(upper=100)
    fc["vk"] = np.hypot(fc["u"], fc["v"]) * 3.6
    fc["partes"] = partes(fc["t"], fc["hr"], fc["vk"])
    fc = fc[(fc.fecha >= DESDE) & (fc.fecha <= HASTA)].drop_duplicates(["modelo", "id", "fecha", "dias_antes"])

    pts = pd.read_csv(os.path.join(AQUI, "puntos.csv"))
    est = pts[pts.tipo == "estacion"].id.tolist()
    meses = sorted({f[:7] for f in fc.fecha})
    ob = pd.concat([pd.read_csv(os.path.join(OBS, f"{m}.csv.gz")) for m in meses if os.path.exists(os.path.join(OBS, f"{m}.csv.gz"))])
    ob = ob[ob.icao.isin(est) & ob.time.str.endswith("18:00")].copy()
    for c in ("temp_c", "viento_ms", "hr"):
        ob[c] = pd.to_numeric(ob[c], errors="coerce")
    ob = ob.dropna(subset=["temp_c", "viento_ms", "hr"])
    ob["fecha"] = ob.time.str[:10]
    ob["vk_obs"] = ob.viento_ms * 3.6
    ob["partes_obs"] = partes(ob.temp_c, ob.hr, ob.vk_obs)
    ob = ob.rename(columns={"icao": "id", "temp_c": "t_obs", "hr": "hr_obs"})[["id", "fecha", "t_obs", "hr_obs", "vk_obs", "partes_obs"]]

    pares = fc.merge(ob, on=["id", "fecha"], how="left")
    cols = ["modelo", "dias_antes", "fecha", "id", "t", "hr", "vk", "partes", "t_obs", "hr_obs", "vk_obs", "partes_obs"]
    pares[cols].sort_values(["fecha", "id", "modelo", "dias_antes"]).round(1).to_csv(os.path.join(AQUI, "pares.csv"), index=False)

    # Prueba en todos los días del verano, solo donde hay medición
    m = pares.dropna(subset=["partes_obs"])
    prueba = []
    for (mod, da), g in m.groupby(["modelo", "dias_antes"]):
        fila = {"modelo": mod, "dias_antes": int(da), "n": int(len(g)),
                "err_t": round(float((g.t - g.t_obs).abs().mean()), 1), "sesgo_t": round(float((g.t - g.t_obs).mean()), 1),
                "err_hr": round(float((g.hr - g.hr_obs).abs().mean()), 0), "err_v": round(float((g.vk - g.vk_obs).abs().mean()), 0)}
        for nivel, k in (("alta", 2), ("critica", 3)):
            p, o = g.partes >= k, g.partes_obs >= k
            fila[nivel] = {"aciertos": int((p & o).sum()), "falsas": int((p & ~o).sum()), "perdidas": int((~p & o).sum()),
                           "nada": int((~p & ~o).sum())}
        prueba.append(fila)

    # Días del evento: lo pronosticado en cada lugar y lo medido en la estación más cercana
    ev = pares[(pares.fecha >= EVENTO[0]) & (pares.fecha <= EVENTO[1])]
    cerca = dict(zip(pts.id, pts.cerca))
    evento = []
    for _, p in pts.iterrows():
        e = ev[ev.id == p.id]
        if e.empty:
            continue
        dias = []
        for f in sorted(e.fecha.unique()):
            x = e[e.fecha == f]
            fila = {"fecha": f, "fc": {}}
            for (mod, da), r in x.groupby(["modelo", "dias_antes"]):
                r = r.iloc[0]
                fila["fc"].setdefault(mod, {})[str(int(da))] = {"t": round(float(r.t), 1), "hr": round(float(r.hr)), "v": round(float(r.vk)), "partes": int(r.partes)}
            idobs = p.id if p.tipo == "estacion" else cerca.get(p.id)
            o = ob[(ob.id == idobs) & (ob.fecha == f)]
            if not o.empty:
                o = o.iloc[0]
                fila["obs"] = {"id": idobs, "t": round(float(o.t_obs), 1), "hr": round(float(o.hr_obs)), "v": round(float(o.vk_obs)), "partes": int(o.partes_obs)}
            dias.append(fila)
        evento.append({"id": p.id, "nombre": p.nombre, "tipo": p.tipo, "cerca": cerca.get(p.id) if isinstance(cerca.get(p.id), str) else None, "dias": dias})

    # Días de condición alta en el verano, por lugar (pronóstico a 2 días con IFS y AIFS)
    temporada = {}
    for pid, g in pares[pares.dias_antes == 2].groupby("id"):
        temporada[pid] = {mod: int((x.partes >= 2).sum()) for mod, x in g.groupby("modelo")}
        temporada[pid]["dias"] = int(g.fecha.nunique())

    out = {"desde": DESDE, "hasta": HASTA, "evento": EVENTO, "umbrales": {"t": T_UMB, "hr": HR_UMB, "v": V_UMB},
           "nombres": dict(zip(pts.id, pts.nombre)), "prueba": prueba, "eventos": evento, "temporada": temporada}
    json.dump(out, open(os.path.join(AQUI, "resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(prueba, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

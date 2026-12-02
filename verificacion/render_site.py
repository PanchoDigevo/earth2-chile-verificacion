"""Genera ../site/index.html (Resumen) y ../site/zona.html (Tu zona) en cada corrida del pipeline.

Uso: python render_site.py            -> regenera con lo que hay en data/ y en historico/data/resultados/
     desde verify.py: render_site(pts)

Fuentes de las cifras:
  - Consolidadas (lo que se presenta como resultado): historico/data/resultados/*.csv, año 2026, pronóstico a 24 h,
    error sin corregir y corregido por estación (corrección aprendida solo con 2025).
  - Últimos días (siempre rotulado "preliminar" hasta juntar 30 días): data/verif_puntos.csv de este pipeline.
  - Lluvia en milímetros: data/verif_lluvia.csv (lluvia.py), pronóstico de 24 h frente a la estación SYNOP de la DMC
    en cada aeródromo; preliminar hasta juntar 30 días.
  - Quebradas hoy: site/quebradas/indicador.json + cuencas.geojson.
Diseño: docs/brief_sitio.md. Lenguaje de aviso/indicador, nunca "alerta"."""
import json, math, os, re
import pandas as pd
import aviso_oficial
import tormenta_vivo
import monitor_lluvia
import direccion
import pronostico_pagina
import zoom_pagina
import cambio
import dmc_oficial
from comun import (CSS_ETAPAS, CSS_NAV, CSS_DEF, JS_DEF, etapas, EVENTOS, GLOSARIO, MESES, a_chile, aviso, d, entero, fecha, hora_chile, nav, num, pie, signo)

AQUI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(AQUI, "..", "site")
CONTORNO = os.path.join(AQUI, "..", "docs", "chile_natural_earth_10m.json")
NARRATIVA = os.path.join(AQUI, "..", "docs", "narrativa_sitio.md")
RES = os.path.join(AQUI, "..", "historico", "data", "resultados")
HIST_INFO = os.path.join(AQUI, "..", "historico", "estaciones.csv")
QUEB = os.path.join(SITE, "quebradas")

# Nombre corto y región de cada aeródromo (el METAR trae nombres en inglés y con abreviaturas).
ESTACIONES = {
    "SCAR": ("Arica", "Arica y Parinacota"), "SCDA": ("Iquique", "Tarapacá"), "SCCF": ("Calama", "Antofagasta"),
    "SCFA": ("Antofagasta", "Antofagasta"), "SCAT": ("Caldera", "Atacama"), "SCSE": ("La Serena", "Coquimbo"),
    "SCER": ("Quintero", "Valparaíso"), "SCSN": ("Santo Domingo", "Valparaíso"), "SCEL": ("Santiago (Pudahuel)", "Metropolitana"),
    "SCTB": ("Tobalaba (Las Condes)", "Metropolitana"),
    "SCIC": ("Curicó", "Maule"), "SCCH": ("Chillán", "Ñuble"), "SCIE": ("Concepción", "Biobío"), "SCGE": ("Los Ángeles", "Biobío"),
    "SCTC": ("Temuco (Maquehue)", "La Araucanía"), "SCQP": ("Temuco (La Araucanía)", "La Araucanía"), "SCPC": ("Pucón", "La Araucanía"),
    "SCVD": ("Valdivia", "Los Ríos"), "SCJO": ("Osorno", "Los Lagos"), "SCTE": ("Puerto Montt", "Los Lagos"),
    "SCAS": ("Puerto Aysén", "Aysén"), "SCCY": ("Coyhaique", "Aysén"), "SCBA": ("Balmaceda", "Aysén"),
    "SCNT": ("Puerto Natales", "Magallanes"), "SCCI": ("Punta Arenas", "Magallanes"), "SCRM": ("Base Frei (Antártica)", "Antártica"),
}

# Modelos comparados, en orden de presentación. (nombre corto, tipo, centro)
MODELOS = {"AIFS": ("AIFS", "Inteligencia artificial", "ECMWF"), "IFS": ("IFS", "Modelo físico", "ECMWF"), "GFS": ("GFS", "Modelo físico", "NOAA")}
ORDEN = list(MODELOS)
# Modelos de Earth-2 corridos por nosotros (earth2/endpoint.py o earth2/correr_pod.py) y la referencia oficial (fetch_dmc.py).
# Solo entran a la comparación diaria, no a las tablas históricas, y aparecen apenas tienen pares.
EXTERNOS = {"WRF-DMC": ("WRF-DMC", "Modelo físico regional, con borde de GFS", "Dirección Meteorológica de Chile"),
            "WRF-DMC-EC": ("WRF-DMC-EC", "Modelo físico regional, con borde de ECMWF", "Dirección Meteorológica de Chile"),
            "FCN3": ("FCN3", "IA · FourCastNet 3", "NVIDIA Earth-2, en el POD de Santiago"),
            "AIFS-POD": ("AIFS-POD", "IA · AIFS", "ECMWF, corrido en el POD de Santiago"),
            "SFNO": ("SFNO", "IA · FourCastNet v2", "NVIDIA Earth-2, en el POD de Santiago")}


def meta(m):
    return MODELOS.get(m) or EXTERNOS.get(m) or (m, "IA", "Earth-2")


def orden_diario(modelos):
    """AIFS, IFS y GFS primero; después los modelos propios que tengan datos (nunca los de prueba)."""
    extra = sorted(x for x in set(modelos) - set(ORDEN) if not str(x).endswith(("SIMULADO", "PRUEBA")) and x != "PERSISTENCIA")
    return [m for m in ORDEN if m in set(modelos)] + extra

# Una sola escala para todo el sitio (tarjetas, mapa, tablas y leyenda). Error medio de temperatura en °C.
UMBRAL_T = (1.5, 3.0)
UMBRAL_W = (1.5, 3.0)
MIN_PARES = 30              # bajo esto, una cifra por estación no se publica
DIAS_CONSOLIDADO = 30       # el bloque de "últimos días" deja de ser preliminar al cumplir esto
NIVELES = {"bueno": "Bueno", "medio": "Aceptable", "alto": "Alto"}

# Regla del indicador de quebradas (misma que quebradas/indicador.py), para calcular umbrales aquí.
B0, B1, B2, B3, KF = -3.63, 0.41, 0.67, 0.70, 0.25


def nivel(v, umbral=UMBRAL_T):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "sin"
    return "bueno" if v < umbral[0] else "medio" if v < umbral[1] else "alto"


def nombre(icao, fallback=""):
    if icao in ESTACIONES:
        return ESTACIONES[icao]
    n = str(fallback or icao).split(",")[0].replace(" Arpt", "").replace(" Intl", "")
    return (n, "")


def chip(nv):
    if nv == "sin":
        return '<span class="chip sin">Sin datos</span>'
    if nv == "prelim":
        return '<span class="chip prelim">Preliminar</span>'
    return f'<span class="chip {nv}"><i aria-hidden="true"></i>{NIVELES[nv]}</span>'


def barra(v, vmax, nv):
    pct = 0 if v is None or (isinstance(v, float) and math.isnan(v)) else max(2, min(100, 100 * v / vmax))
    return f'<span class="bar {nv}" aria-hidden="true"><i style="width:{pct:.0f}%"></i></span>'


def etiqueta_modelo(m):
    corto, tipo, centro = MODELOS[m]
    return f"{corto} ({'IA' if m == 'AIFS' else 'físico'}, {centro})"


def narrativa():
    """docs/narrativa_sitio.md -> (html, aviso_final). Es la fuente de verdad del mensaje de fondo."""
    try:
        texto = open(NARRATIVA, encoding="utf-8").read()
    except Exception:
        return "", ""
    if "\n---\n" in texto:
        texto = texto.split("\n---\n", 1)[1]
    inline = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t.strip())
    bloques, aviso_final, lista = [], "", []

    def cierra_lista():
        nonlocal lista
        if lista:
            bloques.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in lista) + "</ol>"); lista = []
    for parrafo in re.split(r"\n\s*\n", texto.strip()):
        parrafo = parrafo.strip()
        if not parrafo:
            continue
        if parrafo.startswith("## "):
            cierra_lista(); bloques.append(f"<h3>{inline(parrafo[3:])}</h3>")
        elif re.match(r"^\d+\.\s", parrafo):
            for linea in re.split(r"\n(?=\d+\.\s)", parrafo):
                lista.append(re.sub(r"^\d+\.\s+", "", linea.strip()))
        elif parrafo.startswith("*") and parrafo.endswith("*") and not parrafo.startswith("**"):
            cierra_lista(); aviso_final = inline(parrafo.strip("*"))
        else:
            cierra_lista(); bloques.append(f"<p>{inline(' '.join(parrafo.splitlines()))}</p>")
    cierra_lista()
    return "".join(bloques), aviso_final


# ---------- datos consolidados ----------
def leer(nombre_csv):
    try:
        return pd.read_csv(os.path.join(RES, nombre_csv))
    except Exception:
        return pd.DataFrame()


def datos_estaciones():
    """Por aeródromo y modelo: error medio a 24 h en 2026 sin corregir (g) y corregido (c), comparaciones (n) y sesgo
    del período 2025-2026 (s). Solo celdas con al menos MIN_PARES comparaciones. Ordenado de norte a sur."""
    ce, es = leer("correccion_estaciones.csv"), leer("estaciones.csv")
    try:
        info = pd.read_csv(HIST_INFO)
    except Exception:
        return []
    if ce.empty:
        return []
    ce, es = ce[ce.lead_h == 24], (es[es.lead_h == 24] if not es.empty else es)
    out = []
    for r in info.itertuples(index=False):
        m = {}
        for mod in ORDEN:
            x = ce[(ce.modelo == mod) & (ce.icao == r.icao)]
            if x.empty or int(x.n.iloc[0]) < MIN_PARES:
                continue
            s = es[(es.modelo == mod) & (es.icao == r.icao)] if not es.empty else es
            m[mod] = {"g": round(float(x.mae_global.iloc[0]), 2), "c": round(float(x.mae_corregido.iloc[0]), 2),
                      "n": int(x.n.iloc[0]), "s": round(float(s.sesgo.iloc[0]), 2) if len(s) else None}
        if not m:
            continue
        for mod in m:
            m[mod].update(cambio.por_estacion(r.icao, mod))
        corto, region = nombre(r.icao, r.nombre)
        out.append({"icao": r.icao, "nombre": corto, "region": region, "elev": None if pd.isna(r.elev) else int(float(r.elev)),
                    "lat": float(r.lat), "lon": float(r.lon), "m": m})
    return sorted(out, key=lambda e: -e["lat"])


def datos_estaciones_dmc():
    """Lo mismo que datos_estaciones() para la red de estaciones automáticas de la DMC (historico/analizar_dmc.py):
    error a 24 h en 2026 sin corregir y corregido, por estación y modelo, más el viento. Cada estación lleva red="dmc"."""
    ce, es, vi = leer("dmc_correccion_estaciones.csv"), leer("dmc_estaciones.csv"), leer("dmc_viento_estaciones.csv")
    try:
        info = pd.read_csv(os.path.join(AQUI, "..", "historico", "estaciones_dmc.csv"))
    except Exception:
        return []
    if ce.empty:
        return []
    ce = ce[ce.lead_h == 24]; es = es[es.lead_h == 24] if not es.empty else es; vi = vi[vi.lead_h == 24] if not vi.empty else vi
    out = []
    for r in info.itertuples(index=False):
        m = {}
        for mod in ORDEN:
            x = ce[(ce.modelo == mod) & (ce.icao == r.icao)]
            if x.empty or int(x.n.iloc[0]) < MIN_PARES:
                continue
            sx = es[(es.modelo == mod) & (es.icao == r.icao)] if not es.empty else es
            m[mod] = {"g": round(float(x.mae_global.iloc[0]), 2), "c": round(float(x.mae_corregido.iloc[0]), 2),
                      "n": int(x.n.iloc[0]), "s": round(float(sx.sesgo.iloc[0]), 2) if len(sx) else None}
            vx = vi[(vi.modelo == mod) & (vi.icao == r.icao)] if not vi.empty else vi
            if len(vx) and pd.notna(vx.w_mae.iloc[0]):
                m[mod].update(viento=round(float(vx.w_mae.iloc[0]) * 3.6, 1), viento_sesgo=round(float(vx.w_sesgo.iloc[0]) * 3.6, 1))
        if not m:
            continue
        nom = str(r.nombre).strip()
        if "Ã" in nom:                               # acentos dañados por la API de la DMC en catálogos antiguos
            try:
                nom = nom.encode("latin-1").decode("utf-8")
            except UnicodeError:
                pass
        out.append({"icao": r.icao, "red": "dmc", "nombre": nom, "region": str(getattr(r, "region", "") or ""),
                    "elev": None if pd.isna(r.elev) else int(float(r.elev)), "lat": float(r.lat), "lon": float(r.lon), "m": m})
    return sorted(out, key=lambda e: -e["lat"])


def cifras_portada(est):
    """Las tres cifras del Resumen, todas consolidadas (2026, 24 h)."""
    cp = leer("correccion_plazos.csv")
    out = {}
    if not cp.empty:
        c24 = cp[cp.lead_h == 24].set_index("modelo")
        if "AIFS" in c24.index:
            out["aifs_g"], out["aifs_c"], out["aifs_n"] = float(c24.loc["AIFS", "mae_global"]), float(c24.loc["AIFS", "mae_corregido"]), int(c24.loc["AIFS", "n"])
        mejoras = {m: 100 * (1 - c24.loc[m, "mae_corregido"] / c24.loc[m, "mae_global"]) for m in ORDEN if m in c24.index}
        if mejoras:
            out["mejora_min"], out["mejora_max"] = min(mejoras.values()), max(mejoras.values())
            out["mejoras"] = mejoras
            out["g"] = {m: float(c24.loc[m, "mae_global"]) for m in mejoras}
    # ejemplo: el aeródromo donde la corrección más reduce el error de AIFS
    cands = [e for e in est if "AIFS" in e["m"]]
    if cands:
        ej = max(cands, key=lambda e: e["m"]["AIFS"]["g"] - e["m"]["AIFS"]["c"])
        out["ejemplo"] = ej
    return out


def eventos_destacado():
    """La frase de la puerta 'Eventos': el evento con más casos de lluvia y lo que marcó AIFS 72 h antes."""
    er = leer("eventos_resumen.csv")
    if er.empty:
        return None
    x = er[(er.modelo == "AIFS") & (er.lead_h == 72)].copy()
    x["con_lluvia"] = x.aciertos + x.fallas
    x = x[x.con_lluvia > 0]
    if x.empty:
        return None
    r = x.sort_values("con_lluvia", ascending=False).iloc[0]
    return {"evento": r.evento, "aciertos": int(r.aciertos), "total": int(r.con_lluvia)}


def quebradas_hoy():
    """Resumen del indicador de quebradas: niveles de las cuencas con quema relevante, lluvia prevista y umbrales."""
    try:
        ind = json.load(open(os.path.join(QUEB, "indicador.json"), encoding="utf-8"))
        cu = {f["properties"]["id"]: f["properties"] for f in json.load(open(os.path.join(QUEB, "cuencas.geojson"), encoding="utf-8"))["features"]}
    except Exception:
        return None
    prop_min = (ind.get("parametros") or {}).get("prop_min", 0.01)
    factor = ind.get("factor_antecedente", 1.0) or 1.0
    quemadas = []
    for c in ind.get("cuencas", []):
        p = cu.get(c["id"], {})
        if (p.get("prop_hm23") or 0) < prop_min:
            continue
        coef = B1 * p["prop_hm23"] + B2 * (p.get("dnbr_medio") or 0) + B3 * KF
        mm_at = (math.log(0.2 / 0.8) - B0) / coef * 2 / factor
        quemadas.append({"nombre": c["nombre"], "nivel": c["nivel"] if c["nivel"] != "sin_quema" else "bajo", "mm_atencion": mm_at})
    cuenta = {k: sum(1 for q in quemadas if q["nivel"] == k) for k in ("bajo", "atencion", "aviso")}
    mas_cerca = min(quemadas, key=lambda q: q["mm_atencion"]) if quemadas else None
    return {"generado": ind.get("generado"), "mm6": ind.get("mm6", 0), "mm24": ind.get("mm24", 0), "cuenta": cuenta,
            "n_quemadas": len(quemadas), "n_total": len(ind.get("cuencas", [])), "mas_cerca": mas_cerca}


def datos_lluvia(est):
    """Lluvia de 24 h pronosticada frente a la medida (lluvia.py): totales por modelo y, en cada aeródromo de est, su
    estación, sus cuentas por modelo y los últimos días (e["ll"]). None si todavía no hay comparaciones."""
    try:
        import lluvia
        v, par = lluvia.dias(), lluvia.parejas()
    except Exception as e:
        print("AVISO: sin lluvia medida:", type(e).__name__, e)
        return None
    v = v[v.modelo.isin(ORDEN)] if not v.empty else v
    if v.empty:
        return None
    hora = f"{a_chile(v.valid.iloc[0]):%H:%M}".lstrip("0")
    for e in est:
        p, g = par.get(e["icao"]), v[v.icao == e["icao"]]
        if not p or g.empty:
            continue
        donde = "en el mismo aeródromo" if p["km"] < 2 else f"de {p['estacion']}, a {num(p['km'], 1)} km"
        tabla = g.pivot_table(index="valid", values="mm_fc", columns="modelo").join(g.groupby("valid").mm_obs.first()).sort_index().tail(7)
        dias = [{"f": f"{a_chile(t).day} {MESES[a_chile(t).month - 1]}", "o": float(r.mm_obs),
                 "p": {m: float(r[m]) for m in ORDEN if m in r and not pd.isna(r[m])}} for t, r in tabla.iterrows()]
        e["ll"] = {"donde": donde, "m": {m: lluvia.cuentas(x) for m, x in g.groupby("modelo")}, "dias": dias[::-1]}
    n_dias = (v.valid.max() - v.valid.min()).days + 1
    return {"tot": {m: lluvia.cuentas(v[v.modelo == m]) for m in ORDEN if (v.modelo == m).any()}, "desde": v.valid.min(),
            "n_dias": n_dias, "n_est": v.icao.nunique(), "hora": hora, "umbral": lluvia.UMBRAL}


DIA_AERO = d("días-aeródromo", definicion="Cada día en cada aeródromo cuenta una vez: 15 días en 20 aeródromos son 300 días-aeródromo.")


def seccion_lluvia(ll):
    """Resumen: la lluvia en milímetros, por modelo. Preliminar hasta DIAS_CONSOLIDADO días."""
    if not ll:
        return ""
    tot = ll["tot"]
    tarjetas = "".join(
        f'<div class="modelo"><div class="tipo">{MODELOS[m][1]} · {MODELOS[m][2]}</div><div class="nombre">{m}</div>'
        f'<div class="value">{c["avisados"]}<small>de {c["llovio"]}</small></div><div class="que">días con lluvia avisados el día anterior</div>'
        f'<div class="foot">Acertó si llovería o no en {num(100 * c["aciertos"] / c["n"], 0)} % de {entero(c["n"])} {DIA_AERO}; '
        f'{c["falsas"]} {"falsa alarma" if c["falsas"] == 1 else "falsas alarmas"}. Error medio {num(c["mae"], 1)} mm por día'
        f'{f""", {num(c["mae_lluvia"], 1)} mm los días con lluvia""" if c["mae_lluvia"] is not None else ""}.</div></div>'
        for m, c in tot.items())
    mas = [m for m, c in tot.items() if c["medido"] > 0 and c["pronosticado"] > 1.2 * c["medido"]]
    medido = max(c["medido"] for c in tot.values())
    frase = ""
    if medido > 0:
        partes = ", ".join(f'{m} {entero(c["pronosticado"])} mm' for m, c in tot.items())
        frase = (f'<p class="small">Sumando todos los días y aeródromos cayeron {entero(medido)} mm; los modelos pronosticaron {partes}. '
                 + ("Los tres anunciaron más lluvia de la que cayó." if len(mas) == len(tot) else "") + "</p>")
    prelim = ll["n_dias"] < DIAS_CONSOLIDADO
    rotulo = (f'{chip("prelim")} {ll["n_dias"]} días de datos; se consolida al cumplir {DIAS_CONSOLIDADO} días.' if prelim
              else f'{ll["n_dias"]} días de datos.')
    return f"""<section class="card" id="lluvia">
  <div class="sec-head"><h2>Y la lluvia, en milímetros</h2>
  <p class="muted small">Los aeródromos no informan milímetros. Desde el {fecha(ll["desde"])}, comparamos la lluvia de 24 horas que pronosticó cada modelo el día anterior con lo que midió el pluviómetro de la {d("DMC", definicion="Dirección Meteorológica de Chile. Sus estaciones automáticas envían cada hora la lluvia de la última hora a la red de la Organización Meteorológica Mundial.")} en {ll["n_est"]} aeródromos. Cada día va de las {ll["hora"]} a las {ll["hora"]} (hora de Chile) y cuenta como día con lluvia desde {num(ll["umbral"], 0)} mm.</p></div>
  <div class="prelim-bloque"><p class="small">{rotulo}</p><div class="modelos">{tarjetas}</div>{frase}</div>
  <p class="small"><a href="zona.html">Ver la lluvia en tu zona →</a> · <a href="metodo.html#lluvia-mm">Cómo se compara</a></p>
</section>"""


# ---------- mapa de aeródromos (SVG en tres franjas, coloreado con JavaScript) ----------
K = 20.0            # px por grado de latitud
LAT_TOP = -17.0
CX = 0.80           # cos(37°): compresión de la longitud a la latitud media de Chile
FRANJAS = [("Norte", -17.3, -30.6, -71.9, -66.9), ("Centro", -30.6, -43.9, -75.0, -68.6), ("Sur", -43.9, -56.2, -76.0, -66.0)]


def proj(lon, lat):
    return (lon + 76.0) * K * CX, (LAT_TOP - lat) * K


def contorno_path():
    try:
        anillos = json.load(open(CONTORNO))
    except Exception:
        return ""
    partes = []
    for anillo in anillos:
        if len(anillo) < 5:
            continue
        partes.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (proj(lon, lat) for lon, lat in anillo)) + "Z")
    return "".join(partes)


def separar(puntos, dist=14.0, pasos=40):
    """Aleja los puntos que se tapan (a menos de `dist` px) empujándolos de a poco; devuelve las posiciones corregidas."""
    pos = [[x, y] for x, y in puntos]
    for _ in range(pasos):
        movio = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dx, dy = pos[j][0] - pos[i][0], pos[j][1] - pos[i][1]
                d = math.hypot(dx, dy)
                if d < dist:
                    if d < 1e-6:
                        dx, dy, d = 0.0, 1.0, 1.0
                    e = (dist - d) / 2 + 0.3
                    ux, uy = dx / d, dy / d
                    pos[i][0] -= ux * e; pos[i][1] -= uy * e; pos[j][0] += ux * e; pos[j][1] += uy * e
                    movio = True
        if not movio:
            break
    return pos


def mapa_svg(est):
    """Las tres franjas con un punto por aeródromo. Cada punto es un botón (data-icao); el color lo pone el JS.
    Los puntos que caerían uno sobre otro (Tobalaba y Pudahuel) se separan, con una línea fina a su lugar real."""
    path = contorno_path()
    if not path:
        return ""
    figs = []
    for titulo, la0, la1, lo0, lo1 in FRANJAS:
        x0, y0 = proj(lo0, la0); x1, y1 = proj(lo1, la1)
        w, h = x1 - x0, y1 - y0
        dentro = [e for e in est if la1 <= e["lat"] <= la0 and lo0 <= e["lon"] <= lo1]
        dentro.sort(key=lambda e: e.get("red", "aero"))
        reales = [proj(e["lon"], e["lat"]) for e in dentro]
        corr = []                                        # cada red se separa sola: se muestra una a la vez
        for red in sorted({e.get("red", "aero") for e in dentro}):
            corr += separar([p for e, p in zip(dentro, reales) if e.get("red", "aero") == red])
        pts = []
        for e, (xr, yr), (x, y) in zip(dentro, reales, corr):
            etq = e["nombre"].split(" (")[0]
            # la etiqueta va a la derecha del punto; si no cabe antes del borde de la franja, a la izquierda
            cabe = (x1 - x) > 8 * len(etq) + 12
            tx, ancla = (x + 9, "start") if cabe else (x - 9, "end")
            guia = f'<line class="guia" x1="{xr:.1f}" y1="{yr:.1f}" x2="{x:.1f}" y2="{y:.1f}"/>' if math.hypot(x - xr, y - yr) > 1.5 else ""
            pts.append(f'<g class="est sin red-{e.get("red", "aero")}" data-icao="{e["icao"]}" tabindex="0" role="button" aria-label="{e["nombre"]}">'
                       f'<title>{e["nombre"]}</title>{guia}<circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="11"/>'
                       f'<circle class="pt" cx="{x:.1f}" cy="{y:.1f}" r="5"/>'
                       f'<text class="etq" x="{tx:.1f}" y="{y + 4:.1f}" text-anchor="{ancla}">{etq}</text></g>')
        figs.append(f'<figure class="franja"><svg viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}" '
                    f'role="group" aria-label="Zona {titulo.lower()}"><use href="#chile" class="tierra"/>{"".join(pts)}</svg>'
                    f'<figcaption>{titulo}</figcaption></figure>')
    return (f'<svg width="0" height="0" aria-hidden="true" style="position:absolute"><defs><path id="chile" d="{path}"/></defs></svg>'
            f'<div class="mapa">{"".join(figs)}</div>')


def leyenda():
    return (f'<div class="leyenda"><span class="item">{chip("bueno")} menos de {num(UMBRAL_T[0])} °C</span>'
            f'<span class="item">{chip("medio")} {num(UMBRAL_T[0])} a {num(UMBRAL_T[1])} °C</span>'
            f'<span class="item">{chip("alto")} {num(UMBRAL_T[1])} °C o más</span></div>')


# JavaScript del mapa y la ficha, común a Resumen y Tu zona. Recibe los datos en window.ZONA.
JS_MAPA = r"""
<script>
(function(){
  const Z = window.ZONA, E = Z.est, porId = {};
  E.forEach(e => porId[e.icao] = e);
  const st = { modelo: Z.modelo || 'AIFS', estado: 'g', sel: null, red: 'aero' };
  const redDe = e => e.red || 'aero', enRed = () => E.filter(e => redDe(e) === st.red);
  const LUGAR = {aero: 'aeródromo', dmc: 'estación'};
  const fmt = (v, d=1) => v == null ? '–' : Number(v).toLocaleString('es-CL', {minimumFractionDigits:d, maximumFractionDigits:d}).replace('-', '−');
  const niv = v => v == null ? 'sin' : v < 1.5 ? 'bueno' : v < 3 ? 'medio' : 'alto';
  const NIV = {bueno:'Bueno', medio:'Aceptable', alto:'Alto', sin:'Sin datos'};
  const chip = n => `<span class="chip ${n}"><i aria-hidden="true"></i>${NIV[n]}</span>`;
  const val = (e, est) => { const x = e.m[st.modelo]; return x ? x[est || st.estado] : null; };
  const MOD = {AIFS:'la IA de ECMWF (AIFS)', IFS:'el modelo físico de ECMWF (IFS)', GFS:'el modelo físico de NOAA (GFS)'};

  function pintar(){
    document.body.dataset.red = st.red;
    document.querySelectorAll('input[name="red"]').forEach(i => i.checked = i.value === st.red);
    document.querySelectorAll('[data-red-txt]').forEach(el => el.textContent = el.dataset[st.red] || el.textContent);
    const peores = enRed().filter(e => val(e) != null).sort((a,b) => val(b) - val(a)).slice(0, 3).map(e => e.icao);
    document.querySelectorAll('.est').forEach(g => {
      const e = porId[g.dataset.icao]; if (!e) return;
      const v = val(e), sel = e.icao === st.sel;
      g.setAttribute('class', 'est red-' + redDe(e) + ' ' + niv(v) + (sel ? ' sel' : '') + (sel || peores.includes(e.icao) ? ' con-etq' : ''));
      g.querySelector('title').textContent = e.nombre + ': ' + (v == null ? 'sin datos suficientes' : fmt(v) + ' °C de error medio');
      g.setAttribute('aria-label', e.nombre + ', ' + (v == null ? 'sin datos' : fmt(v) + ' grados de error medio'));
    });
    if (Z.ficha) { ficha(); tabla(); document.dispatchEvent(new CustomEvent('zona:sel', {detail: {icao: st.sel, modelo: st.modelo}})); }
    document.querySelectorAll('[data-estado-txt]').forEach(el => el.textContent = st.estado === 'g' ? 'sin corregir' : 'corregido por estación');
  }

  // Última lectura de la red DMC (rama datos-en-vivo, cada 10 min): se lee al elegir la primera estación DMC
  let dmcAhora = null, dmcPedido = false;
  function ahora(e){
    if (redDe(e) !== 'dmc') return '';
    if (!dmcPedido) { dmcPedido = true;
      fetch('https://raw.githubusercontent.com/PanchoDigevo/earth2-chile-verificacion/datos-en-vivo/envivo/dmc.json?t=' + Date.now())
        .then(r => r.ok ? r.json() : null).then(d => { if (d) { dmcAhora = {}; d.estaciones.forEach(x => dmcAhora['D' + x.c] = x); ficha(); } }).catch(() => {}); }
    const x = dmcAhora && dmcAhora[e.icao]; if (!x) return '';
    const h = new Date(x.t * 1000).toLocaleTimeString('es-CL', {timeZone: 'America/Santiago', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
    const R = ['N','NE','E','SE','S','SO','O','NO'], rumbo = x.dir == null ? '' : ' del ' + R[Math.round(x.dir / 45) % 8];
    return `<div class="ahora-dmc"><span class="lbl">Ahora, a las ${h}</span>
      <p><strong>${fmt(x.temp)} °C</strong>${x.hr != null ? ` · humedad ${Math.round(x.hr)} %` : ''} · viento ${x.v ?? '–'} km/h${rumbo}${x.r != null ? `, racha ${x.r} km/h` : ''} · lluvia ${fmt(x.mm24)} mm en 24 h</p>
      <p class="muted small">Lectura provisoria de la estación, sin revisar. Todas en el mapa de <a href="envivo.html#dmc">En vivo</a>.</p></div>`;
  }

  function ficha(){
    const box = document.getElementById('ficha'); const e = porId[st.sel]; if (!box || !e) return;
    const x = e.m[st.modelo];
    let cuerpo;
    if (!x) cuerpo = `<p class="muted">Sin datos suficientes de ${st.modelo} en ${redDe(e) === 'dmc' ? 'esta estación' : 'este aeródromo'}.</p>`;
    else {
      const mej = 100 * (1 - x.c / x.g);
      const frase_c = x.c < x.g ? `Con la corrección por estación queda en <strong>${fmt(x.c)} °C</strong>: ${fmt(mej, 0)} % menos.`
                                : `Aquí la corrección no ayuda: queda en ${fmt(x.c)} °C.`;
      const sesgo = (x.s != null && Math.abs(x.s) >= 0.5) ? ` Tiende a pronosticar ${fmt(Math.abs(x.s))} °C más ${x.s < 0 ? 'frío' : 'calor'} de lo que ocurre.` : '';
      cuerpo = `<div class="antes-despues"><div><span class="lbl">Sin corregir</span><span class="v">${fmt(x.g)}<small>°C</small></span>${chip(niv(x.g))}</div>
        <span class="flecha" aria-hidden="true">→</span>
        <div><span class="lbl">Corregido</span><span class="v">${fmt(x.c)}<small>°C</small></span>${chip(niv(x.c))}</div></div>
        <p>En ${e.nombre}, ${MOD[st.modelo]} se equivoca en promedio <strong>${fmt(x.g)} °C</strong> al pronosticar la temperatura de mañana. ${frase_c}${sesgo}</p>`;
    }
    const filas = ['AIFS','IFS','GFS'].map(m => { const y = e.m[m]; return `<tr${m === st.modelo ? ' class="actual"' : ''}><td class="l">${m}</td><td class="num">${y ? fmt(y.g) + ' °C' : '–'}</td><td class="num">${y ? fmt(y.c) + ' °C' : '–'}</td></tr>`; }).join('');
    const n = x ? x.n : 0;
    box.innerHTML = `<div class="ficha-cab"><h2>${e.nombre}</h2><p class="muted small">${e.region}${e.elev != null ? ' · ' + e.elev.toLocaleString('es-CL') + ' m de altura' : ''}</p></div>
      ${ahora(e)}
      ${cuerpo}
      ${x && x.movil != null ? `<p class="small">Corregir con los últimos 45 días en vez de 2025: ${fmt(x.movil)} °C frente a ${fmt(x.fija)} °C. ${x.gana === 'móvil' ? 'Aquí gana la corrección móvil.' : x.gana === 'fija' ? 'Aquí gana la corrección de 2025.' : 'Aquí dan casi lo mismo.'}</p>` : ''}
      ${x && x.deriva != null ? `<p class="small"><span class="chip medio"><i></i>En deriva</span> En los últimos 30 días, este modelo pronosticó aquí ${fmt(Math.abs(x.deriva))} °C más ${x.deriva < 0 ? 'frío' : 'calor'} de lo que corresponde a su error de 2025.</p>` : ''}
      ${x && x.viento != null ? `<p class="small">Viento: ${MOD[st.modelo]} se equivoca en promedio ${fmt(x.viento, 0)} km/h en la velocidad de mañana${Math.abs(x.viento_sesgo) >= 3 ? (x.viento_sesgo > 0 ? ', y tiende a pronosticar más viento del que hay' : ', y tiende a pronosticar menos viento del que hay') : ''}${x.rafaga != null ? `; en las ráfagas, ${fmt(x.rafaga, 0)} km/h` : (st.modelo === 'AIFS' ? '; AIFS no pronostica ráfagas' : '')}.</p>` : ''}
      <table class="mini"><thead><tr><th class="l">Modelo</th><th>Sin corregir</th><th>Corregido</th></tr></thead><tbody>${filas}</tbody></table>
      <p class="muted small">Error medio de la temperatura pronosticada con 24 h de anticipación, ${n.toLocaleString('es-CL')} comparaciones en 2026${redDe(e) === 'dmc' ? ', contra lo medido por esta estación automática de la Dirección Meteorológica de Chile' : ''}. <a href="#${e.icao}">Enlace a esta estación</a></p>
      ${lluvia(e)}`;
  }

  function lluvia(e){
    const L = Z.lluvia; if (!L || redDe(e) === 'dmc') return '';
    if (!e.ll) return `<h3>Lluvia</h3><p class="small muted">Este aeródromo no tiene un pluviómetro de la DMC a menos de 15 km y a una altura parecida.</p>`;
    const c = e.ll.m[st.modelo];
    const dias = n => n === 1 ? '1 día' : n + ' días', cap = t => t[0].toUpperCase() + t.slice(1);
    const txt = !c ? `<p class="muted small">Sin comparaciones de lluvia de ${st.modelo} en este aeródromo.</p>` :
      `<p class="small">Desde el ${L.desde}, el pluviómetro de la DMC ${e.ll.donde}${e.ll.donde.startsWith('en ') ? '' : ','} midió ${L.umbral} mm o más en <strong>${c.llovio} de ${dias(c.n)}</strong>.
       ${c.llovio ? `${cap(MOD[st.modelo])} avisó la lluvia el día anterior ${c.avisados === c.llovio ? (c.llovio === 1 ? 'ese día' : 'en los ' + c.llovio) : (c.avisados === 0 ? 'en ninguno' : 'en ' + c.avisados + (c.llovio === 1 ? '' : ' de esos ' + c.llovio))}` : `${cap(MOD[st.modelo])} no tenía lluvia que avisar`}${c.falsas ? `${c.llovio ? ', y' : ', pero'} anunció lluvia que no cayó en ${dias(c.falsas)}` : ''}.
       Se equivocó en promedio ${fmt(c.mae)} mm por día${c.mae_lluvia != null ? ` (${fmt(c.mae_lluvia)} mm los días con lluvia)` : ''}.</p>`;
    const mm = v => v == null ? '–' : fmt(v);
    const filas = e.ll.dias.map(x => `<tr><td class="l">${x.f}</td><td class="num${x.o >= L.umbral ? ' mejor' : ''}">${mm(x.o)}</td>${['AIFS','IFS','GFS'].map(m => `<td class="num${m === st.modelo ? ' sel' : ''}">${mm(x.p[m])}</td>`).join('')}</tr>`).join('');
    return `<h3>Lluvia</h3>${txt}
      <table class="mini"><thead><tr><th class="l">Día</th><th>Medido</th><th>AIFS</th><th>IFS</th><th>GFS</th></tr></thead><tbody>${filas}</tbody></table>
      <p class="muted small">Milímetros en 24 h hasta las ${L.hora} de cada día, últimos días con datos. Pronóstico hecho el día anterior.</p>`;
  }

  function tabla(){
    const tb = document.querySelector('#tabla-est tbody'); if (!tb) return;
    const filas = enRed().filter(e => e.m[st.modelo]).sort((a,b) => val(b,'g') - val(a,'g'));
    tb.innerHTML = filas.map(e => { const x = e.m[st.modelo], mej = 100 * (1 - x.c / x.g);
      return `<tr data-icao="${e.icao}" tabindex="0"${e.icao === st.sel ? ' class="actual"' : ''}><td class="l">${e.nombre}<span class="region">${e.region}</span></td>
        <td class="num">${fmt(x.g)} °C</td><td class="num">${fmt(x.c)} °C</td><td class="num">${x.c < x.g ? '−' + fmt(mej, 0) : '+' + fmt(-mej, 0)} %</td><td>${chip(niv(val(e)))}</td></tr>`; }).join('');
    const cab = document.getElementById('tabla-modelo'); if (cab) cab.textContent = st.modelo;
    const tl = document.querySelector('#tabla-lluvia tbody'); if (!tl) return;
    tl.innerHTML = E.filter(e => e.ll && e.ll.m[st.modelo]).map(e => { const c = e.ll.m[st.modelo];
      return `<tr data-icao="${e.icao}"${e.icao === st.sel ? ' class="actual"' : ''}><td class="l">${e.nombre}<span class="region">Pluviómetro ${e.ll.donde.replace('en el mismo aeródromo', 'en el aeródromo')}</span></td>
        <td class="num">${c.n}</td><td class="num">${c.llovio}</td><td class="num">${c.llovio ? c.avisados : '–'}</td><td class="num">${c.falsas}</td><td class="num">${fmt(c.mae)} mm</td></tr>`; }).join('');
    document.querySelectorAll('[data-modelo-txt]').forEach(el => el.textContent = st.modelo);
  }

  function opciones(){
    const s = document.getElementById('estacion'); if (!s || s.dataset.red === st.red) return;
    s.innerHTML = enRed().map(e => `<option value="${e.icao}">${e.nombre}${e.region ? ' · ' + e.region : ''}</option>`).join('');
    s.dataset.red = st.red;
  }
  function elegir(icao, desplazar){
    if (!porId[icao]) return;
    if (Z.navegar) { location.href = 'zona.html#' + icao; return; }
    st.sel = icao; st.red = redDe(porId[icao]); opciones(); pintar();
    const s = document.getElementById('estacion'); if (s) s.value = icao;
    if (location.hash.slice(1) !== icao) history.replaceState(null, '', '#' + icao);
    if (desplazar) document.getElementById('ficha').scrollIntoView({behavior:'smooth', block:'nearest'});
  }

  document.addEventListener('click', ev => {
    const g = ev.target.closest('.est'); if (g) { elegir(g.dataset.icao, true); return; }
    const tr = ev.target.closest('#tabla-est tr[data-icao], #tabla-lluvia tr[data-icao]'); if (tr) elegir(tr.dataset.icao, true);
  });
  document.addEventListener('keydown', ev => {
    if (ev.key !== 'Enter' && ev.key !== ' ') return;
    const g = ev.target.closest && (ev.target.closest('.est') || ev.target.closest('#tabla-est tr[data-icao]'));
    if (g) { ev.preventDefault(); elegir(g.dataset.icao, true); }
  });
  document.querySelectorAll('input[name="modelo"]').forEach(i => i.addEventListener('change', () => { st.modelo = i.value; pintar(); }));
  document.querySelectorAll('input[name="estado"]').forEach(i => i.addEventListener('change', () => { st.estado = i.value; pintar(); }));
  // Cambio de red: la estación más cercana a la elegida, en la otra red
  document.querySelectorAll('input[name="red"]').forEach(i => i.addEventListener('change', () => {
    const a = porId[st.sel], otras = E.filter(e => redDe(e) === i.value); if (!otras.length) return;
    const d = e => a ? (e.lat - a.lat) ** 2 + ((e.lon - a.lon) * Math.cos(a.lat * Math.PI / 180)) ** 2 : 0;
    elegir(otras.reduce((m, e) => d(e) < d(m) ? e : m).icao, false);
  }));
  const s = document.getElementById('estacion'); if (s) s.addEventListener('change', () => elegir(s.value, false));
  window.addEventListener('hashchange', () => elegir(location.hash.slice(1), false));

  const h = location.hash.slice(1);
  st.sel = porId[h] ? h : (Z.inicial || (E[0] && E[0].icao));
  if (porId[st.sel]) st.red = redDe(porId[st.sel]);
  opciones();
  if (s) s.value = st.sel;
  pintar();
})();
</script>
"""


# ---------- estilos ----------
CSS = """
/* Una columna de 1080 px; lo consolidado antes que lo preliminar; cada número con su explicación al lado.
   Neutros fríos con leve sesgo azul (cielo y hielo), acento verde glaciar; semáforo fijo y siempre con texto. */
:root{
  --bg:#f4f6f8; --surface:#ffffff; --fg:#17212b; --muted:#5a6977; --line:#d8dfe6; --line-soft:#e9eef2;
  --accent:#0e7c86; --accent-soft:#d7eef0; --tierra:#e3e9ee; --costa:#9fb0bd;
  --bueno:#0ca30c; --medio:#c98500; --alto:#d03b3b; --sin:#8a99a6;
  --font-display:"Sora",system-ui,-apple-system,"Segoe UI",sans-serif;
  --font-body:"Source Sans 3","Source Sans Pro",system-ui,-apple-system,"Segoe UI",sans-serif;
  --font-data:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  --radius:10px; color-scheme:light;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#111821; --surface:#19222c; --fg:#e7ecf1; --muted:#9fadba; --line:#2c3845; --line-soft:#232e3a;
  --accent:#44bcc6; --accent-soft:#163b40; --tierra:#243040; --costa:#4f6071;
  --bueno:#2fbf2f; --medio:#e0a428; --alto:#ee6a6a; --sin:#7d8c99; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#111821; --surface:#19222c; --fg:#e7ecf1; --muted:#9fadba; --line:#2c3845; --line-soft:#232e3a;
  --accent:#44bcc6; --accent-soft:#163b40; --tierra:#243040; --costa:#4f6071;
  --bueno:#2fbf2f; --medio:#e0a428; --alto:#ee6a6a; --sin:#7d8c99; color-scheme:dark}
*{box-sizing:border-box}
body:not([data-red="dmc"]) .est.red-dmc,body[data-red="dmc"] .est.red-aero{display:none}
.ahora-dmc{background:var(--accent-soft);border-radius:8px;padding:8px 12px;margin:6px 0 10px}
.ahora-dmc p{margin:2px 0}
.ahora-dmc .lbl{font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
html,body{margin:0}
body{background:var(--bg);color:var(--fg);font-family:var(--font-body);font-size:17px;line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:2px}
a:focus-visible,button:focus-visible,summary:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:4px}
.wrap{max-width:1080px;margin:0 auto;padding-inline:16px;padding-block:24px 56px;display:grid;gap:32px}
@media (min-width:720px){.wrap{padding-inline:28px;padding-block:40px 72px;gap:44px}}
h1,h2,h3{font-family:var(--font-display);text-wrap:balance;margin:0;letter-spacing:-.01em}
h1{font-size:clamp(26px,3.8vw,40px);line-height:1.15;font-weight:600;max-width:26ch}
h2{font-size:22px;font-weight:600}
h3{font-size:17px;font-weight:600}
p{margin:0;max-width:65ch}
.eyebrow{font-family:var(--font-display);font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);font-weight:600}
.muted{color:var(--muted)}
.small{font-size:14.5px}
header{display:grid;gap:12px}
header .lead{font-size:19px;color:var(--muted);max-width:60ch}
.aviso{border-left:3px solid var(--accent);padding:10px 14px;background:var(--accent-soft);border-radius:0 var(--radius) var(--radius) 0;max-width:72ch}
.aviso p{max-width:none}
section{display:grid;gap:14px}
.sec-head{display:grid;gap:6px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;display:grid;gap:12px;min-width:0}
/* cifras de la portada */
.cifras{display:grid;gap:12px;grid-template-columns:1fr}
@media (min-width:760px){.cifras{grid-template-columns:repeat(3,minmax(0,1fr))}}
.cifra{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px;display:grid;gap:6px;align-content:start}
.cifra .v{font-family:var(--font-display);font-size:42px;font-weight:600;line-height:1.05;letter-spacing:-.02em}
.cifra .v small{font-size:18px;font-weight:500;color:var(--muted);margin-left:3px}
.cifra .v .flecha{color:var(--muted);font-weight:400;margin:0 6px}
.cifra p{font-size:15.5px}
.cifra.principal{border-color:var(--accent)}
/* puertas de entrada */
.puertas{display:grid;gap:12px;grid-template-columns:1fr}
@media (min-width:760px){.puertas{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:1100px){.puertas{grid-template-columns:repeat(4,minmax(0,1fr))}}
.puerta{display:grid;gap:6px;align-content:start;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px;color:var(--fg);text-decoration:none}
.puerta:hover{border-color:var(--accent)}
.puerta .q{font-family:var(--font-display);font-weight:600;font-size:18px}
.puerta .ir{color:var(--accent);font-weight:600;font-size:15px}
.puerta p{font-size:15.5px;color:var(--muted)}
.confianza{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:14.5px;color:var(--muted)}
/* controles */
.controles{display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center}
.selector{display:flex;flex-wrap:wrap;gap:6px;border:0;padding:0;margin:0;align-items:center}
.selector legend{float:left;margin-right:6px;padding:0}
.selector label{position:relative;cursor:pointer;border:1px solid var(--line);border-radius:999px;padding:5px 13px;font-size:14.5px;font-weight:600;background:var(--bg)}
.selector label .muted{font-weight:400;font-size:13px}
.selector input{position:absolute;opacity:0;width:0;height:0;margin:0}
.selector label:has(input:checked){background:var(--accent-soft);border-color:var(--accent)}
.selector label:has(input:focus-visible){outline:2px solid var(--accent);outline-offset:2px}
select{font:inherit;font-size:16px;padding:7px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--fg);max-width:100%}
/* mapa */
.mapa{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:flex-start;justify-content:center}
.franja{margin:0;display:grid;gap:4px;justify-items:center}
.franja svg{max-width:100%;height:auto;display:block;overflow:hidden}
.franja figcaption{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:600}
.tierra{fill:var(--tierra);stroke:var(--costa);stroke-width:.6;vector-effect:non-scaling-stroke}
.est{cursor:pointer;outline:none}
.est .hit{fill:transparent}
.est .pt{stroke:var(--surface);stroke-width:2;fill:var(--sin)}
.est .guia{stroke:var(--muted);stroke-width:1;opacity:.7}
.est.bueno .pt{fill:var(--bueno)} .est.medio .pt{fill:var(--medio)} .est.alto .pt{fill:var(--alto)}
.est .etq{display:none;font:600 10px var(--font-body);fill:var(--fg);paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round}
.est.con-etq .etq{display:block}
.est.sel .pt{stroke:var(--fg);stroke-width:2.5;r:7}
.est:focus-visible .pt{stroke:var(--accent);stroke-width:3}
.est:hover .pt{r:7}
.leyenda{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:14px;color:var(--muted);align-items:center}
.leyenda span.item{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;padding:2px 9px 2px 7px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--fg);white-space:nowrap}
.chip i{width:8px;height:8px;border-radius:50%;background:var(--sin)}
.chip.bueno i{background:var(--bueno)} .chip.medio i{background:var(--medio)} .chip.alto i{background:var(--alto)}
.chip.sin{color:var(--muted)} .chip.prelim{color:var(--muted);border-style:dashed}
/* tu zona */
.zona{display:grid;gap:20px}
@media (min-width:900px){.zona{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);align-items:start}}
.ficha{position:relative}
@media (min-width:900px){.ficha{position:sticky;top:72px}}
.ficha-cab{display:grid;gap:2px}
.antes-despues{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.antes-despues > div{display:grid;gap:2px;justify-items:start}
.antes-despues .lbl{font-size:13px;color:var(--muted)}
.antes-despues .v{font-family:var(--font-display);font-size:34px;font-weight:600;line-height:1.1}
.antes-despues .v small{font-size:16px;font-weight:500;color:var(--muted);margin-left:2px}
.antes-despues .flecha{font-size:24px;color:var(--muted)}
/* tablas */
.tabla{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line-soft);text-align:right;vertical-align:middle;white-space:nowrap}
th{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:600;border-bottom:1px solid var(--line)}
th.l,td.l{text-align:left}
td.num{font-family:var(--font-data);font-size:14px;font-variant-numeric:tabular-nums}
td .region{display:block;font-size:13px;color:var(--muted)}
tr.actual td{background:var(--accent-soft)}
#tabla-est tbody tr,#tabla-lluvia tbody tr{cursor:pointer}
#tabla-est tbody tr:hover td,#tabla-lluvia tbody tr:hover td{background:color-mix(in srgb,var(--accent) 8%,transparent)}
.ficha h3{margin-top:6px}
table.mini td.sel{background:var(--accent-soft)}
.modelo .que{font-size:14.5px;margin-bottom:4px}
table.mini{font-size:14.5px} table.mini th,table.mini td{padding:6px 8px}
td.medida{min-width:9.5em}
.medida-in{display:inline-grid;grid-template-columns:72px auto;gap:8px;align-items:center;justify-items:end}
.bar{display:block;width:72px;height:8px;border-radius:4px;background:var(--line-soft);overflow:hidden}
.bar i{display:block;height:100%;border-radius:4px;background:var(--sin)}
.bar.bueno i{background:var(--bueno)} .bar.medio i{background:var(--medio)} .bar.alto i{background:var(--alto)}
td.plazo{font-weight:600;vertical-align:top} tr.sep td{border-top:1px solid var(--line)}
td.modelo-nombre{font-weight:600} td.modelo-nombre .tipo{display:block;font-size:12px;color:var(--muted);font-weight:400}
td.num.mejor{font-weight:700;color:var(--accent)}
/* bloque preliminar */
.prelim-bloque{border:1px dashed var(--line);border-radius:var(--radius);padding:16px;display:grid;gap:12px;background:var(--surface)}
.modelos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
@media (max-width:640px){.modelos{grid-template-columns:1fr}}
.modelo{border:1px solid var(--line);border-radius:var(--radius);padding:12px 14px;display:grid;gap:2px;align-content:start;background:var(--bg)}
.modelo .tipo{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:600}
.modelo .nombre{font-family:var(--font-display);font-size:18px;font-weight:600}
.modelo .value{font-family:var(--font-display);font-size:28px;font-weight:600;line-height:1.1}
.modelo .value small{font-size:15px;font-weight:500;color:var(--muted);margin-left:2px}
.modelo .foot{font-size:13px;color:var(--muted)}
/* narrativa y desplegables */
.narrativa{display:grid;gap:12px;max-width:68ch}
.narrativa p{max-width:none}
.narrativa ol{margin:0;padding-left:1.25em;display:grid;gap:8px}
details{border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);padding:0}
summary{cursor:pointer;padding:12px 16px;font-weight:600;font-family:var(--font-display);font-size:15.5px;list-style:none;display:flex;justify-content:space-between;gap:12px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--muted);font-weight:400}
details[open] summary::after{content:"–"}
details .body{padding:0 16px 16px;display:grid;gap:12px}
details .body p{max-width:72ch}
footer{border-top:1px solid var(--line);padding-top:20px;display:grid;gap:8px;font-size:14px;color:var(--muted)}
footer p{max-width:85ch}
@media (max-width:600px){.cifra .v{font-size:36px}}
@media (prefers-reduced-motion:no-preference){.est .pt{transition:r .15s ease}}
"""


def head(titulo, descripcion):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@400;600&display=swap">
<style>{CSS}{CSS_NAV}{CSS_DEF}{CSS_ETAPAS}{aviso_oficial.CSS}{tormenta_vivo.CSS}{monitor_lluvia.CSS}{direccion.CSS}{cambio.CSS_CAMBIO}{zoom_pagina.CSS}{pronostico_pagina.CSS}{CSS_PORTADA}</style>
</head>"""


def escribir(nombre_archivo, html):
    os.makedirs(SITE, exist_ok=True)
    with open(os.path.join(SITE, nombre_archivo), "w", encoding="utf-8") as f:
        f.write(html)
    return len(html) // 1024


# ---------- página: Resumen ----------
CSS_PORTADA = """
.hero{display:grid;gap:22px;align-items:start}
@media (min-width:960px){.hero{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:36px}}
.hero h1{font-size:clamp(32px,4.4vw,52px);line-height:1.04;letter-spacing:-.025em;margin:6px 0 14px}
.hero .lead{font-size:18.5px;max-width:52ch;margin:0 0 20px}
.hero .buscar{max-width:none}
.hero .buscar input{font-size:18px;padding:15px 16px 15px 44px}
.hero .sugeridas{margin-top:12px}
.vivo{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:18px;padding:20px 22px;
  background:linear-gradient(160deg,color-mix(in srgb,var(--accent) 16%,var(--surface)),var(--surface) 70%);display:grid;gap:12px;min-height:260px}
.vivo .lugar{font-family:var(--font-display);font-weight:600;font-size:20px}
.vivo .lugar small{display:block;font:13px var(--font-body);color:var(--muted);font-weight:400}
.vivo .grande{font-family:var(--font-display);font-size:84px;font-weight:600;line-height:.95;letter-spacing:-.04em}
.vivo .grande small{font-size:30px;color:var(--muted);font-weight:500;letter-spacing:0}
.vivo .v-cab{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.vivo .cielo-txt{display:flex;align-items:center;gap:8px;font-size:17px;font-weight:600}
.vivo .mm{font-size:15px;display:flex;gap:16px;flex-wrap:wrap}
.vivo .mm b{font-family:var(--font-display);font-size:19px}
.vivo .prox{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;border-top:1px solid var(--line-soft);padding-top:12px}
.vivo .prox div{text-align:center;display:grid;gap:2px}
.vivo .prox .h{font:12px var(--font-data);color:var(--muted)}
.vivo .prox .t{font-family:var(--font-display);font-weight:600;font-size:18px}
.vivo .prox .l{font-size:11.5px;color:var(--lluvia);min-height:14px}
.vivo .fuente{font-size:12.5px;color:var(--muted)}
.vivo a.ir{font-weight:600;text-decoration:none}
.banda-cifras{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:18px 0}
.banda-cifras div{display:grid;gap:4px}
.banda-cifras .v{font-family:var(--font-display);font-size:34px;font-weight:600;letter-spacing:-.02em;line-height:1}
.banda-cifras .v small{font-size:16px;color:var(--muted);font-weight:500}
.banda-cifras p{margin:0;font-size:14px;color:var(--muted);max-width:30ch}
.prueba .mapa{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.prueba .mapa svg{width:100%;height:auto}
.prueba{display:grid;gap:16px}
@media (min-width:1050px){.prueba{grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:start}}
.prueba .card h2{font-size:22px}
.puerta-mini{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.puerta-mini a{display:grid;gap:6px;padding:16px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);text-decoration:none;color:var(--fg)}
.puerta-mini a:hover{border-color:var(--accent)}
.puerta-mini .q{font-family:var(--font-display);font-weight:600;font-size:17px}
.puerta-mini p{margin:0;font-size:14px;color:var(--muted)}
.puerta-mini .ir{font-size:14px;font-weight:600;color:var(--accent)}
.sec-titulo{display:grid;gap:4px}
.sec-titulo h2{font-size:clamp(24px,2.6vw,32px)}
"""


JS_PORTADA = r"""
<script>
(function(){
  const L = window.COMUNAS || [], DIA3 = ['dom','lun','mar','mié','jue','vie','sáb'];
""" + pronostico_pagina.ICONOS_JS + r"""
  const n = (v, d=0) => v == null ? '–' : Number(v).toLocaleString('es-CL', {minimumFractionDigits:d, maximumFractionDigits:d}).replace('-', '−');
  const sinT = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const $ = id => document.getElementById(id);
  const ir = id => { try { localStorage.setItem('comuna', id); } catch (e) {} location.href = 'pronostico.html#' + id; };
  const inp = $('h-buscar'), ul = $('h-res'); let hits = [], act = -1;
  const pinta = () => { ul.innerHTML = hits.map((c, i) => `<li role="option" aria-selected="${i === act}" data-id="${c.id}"><span>${c.n}</span><span class="r">${c.r}</span></li>`).join(''); ul.hidden = !hits.length; inp.setAttribute('aria-expanded', String(!!hits.length)); };
  inp.addEventListener('input', () => { const q = sinT(inp.value.trim());
    hits = q ? L.filter(c => sinT(c.n).includes(q) || sinT(c.r).includes(q)).sort((a, b) => (sinT(b.n).startsWith(q) - sinT(a.n).startsWith(q)) || (b.p - a.p)).slice(0, 7) : [];
    act = hits.length ? 0 : -1; pinta(); });
  inp.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowDown') { act = Math.min(act + 1, hits.length - 1); pinta(); ev.preventDefault(); }
    else if (ev.key === 'ArrowUp') { act = Math.max(act - 1, 0); pinta(); ev.preventDefault(); }
    else if (ev.key === 'Enter' && hits[act]) { ir(hits[act].id); }
    else if (ev.key === 'Escape') { ul.hidden = true; } });
  ul.addEventListener('mousedown', ev => { const li = ev.target.closest('li'); if (li) { ir(li.dataset.id); ev.preventDefault(); } });
  document.addEventListener('click', ev => { if (!ev.target.closest('.buscar')) ul.hidden = true; });
  document.querySelectorAll('.hero .sugeridas button').forEach(b => b.addEventListener('click', () => ir(b.dataset.id)));
  let id = 'Q188002'; try { id = localStorage.getItem('comuna') || id; } catch (e) {}
  const c = L.find(x => x.id === id) || L.find(x => x.id === 'Q188002');
  if (!c) return;
  $('v-lugar').innerHTML = `${c.n}<small>${c.r}</small>`; $('v-ir').href = 'pronostico.html#' + c.id;
  Promise.all([fetch('datos/pronostico_48h.json?t=' + Math.floor(Date.now() / 3e5)).then(r => r.ok ? r.json() : null).catch(() => null),
               fetch('datos/pronostico_15d.json?t=' + Math.floor(Date.now() / 36e5)).then(r => r.ok ? r.json() : null).catch(() => null)]).then(([a, b]) => {
    const d = a && a.comunas[c.id], q = b && b.comunas[c.id], hoy = new Date();
    const f = `${hoy.getFullYear()}-${String(hoy.getMonth() + 1).padStart(2, '0')}-${String(hoy.getDate()).padStart(2, '0')}`;
    const qh = q ? q.find(x => x.f === f) : null, deHoy = d ? d.pasos.filter(p => p.c.slice(0, 10) === f) : [];
    const p0 = d && d.pasos.length ? d.pasos[0] : null, c0 = p0 ? CIELO_P(p0, Number(p0.c.slice(11, 13))) : null;
    if (c0) $('v-cielo').innerHTML = `${icono(c0, 30)}<span>${c0.t}</span>`;
    if (d && d.obs) { $('v-temp').innerHTML = `${n(d.obs.t)}<small>°</small>`; $('v-fuente').textContent = `Ahora: medido a las ${d.obs.hora} en ${d.obs.nombre}. Máxima y mínima: pronóstico.`; }
    else if (d && d.pasos.length) { $('v-temp').innerHTML = `${n(d.pasos[0].t)}<small>°</small>`; $('v-fuente').textContent = 'Pronóstico: no hay una estación cerca que mida ahora'; }
    const mx = qh ? qh.tmax[1] : (deHoy.length ? Math.max(...deHoy.map(p => p.t)) : null);
    const mn = qh && qh.tmin[1] != null ? qh.tmin[1] : (deHoy.length ? Math.min(...deHoy.map(p => p.t)) : null);
    const mm = deHoy.reduce((s, p) => s + (p.p || 0), 0);
    $('v-mm').innerHTML = `<span>Hoy, máx. <b>${n(mx)}°</b></span><span>mín. <b>${n(mn)}°</b></span><span>${mm >= 1 ? `Lluvia <b>${n(mm, mm < 10 ? 1 : 0)} mm</b>` + (qh ? ` · ${n(qh.p1)} %` : '') : 'Sin lluvia importante'}</span>`;
    if (d) $('v-prox').innerHTML = d.pasos.slice(0, 4).map(p => { const h = p.c.slice(11, 13), dd = new Date(p.c.slice(0, 10) + 'T12:00');
      return `<div><span class="h">${p.c.slice(0, 10) === f ? '' : DIA3[dd.getDay()] + ' '}${h}h</span><span>${icono(CIELO_P(p, Number(h)), 22)}</span><span class="t">${n(p.t)}°</span><span class="l">${p.p >= 0.5 ? n(p.p, 1) + ' mm' : ''}</span></div>`; }).join('');
  });
})();
</script>"""


def pagina_resumen(est, ahora, ll=None):
    c = cifras_portada(est)
    ev = eventos_destacado()
    q = quebradas_hoy()
    narr_html, narr_aviso = narrativa()
    n_est = len(est)
    com = pd.read_csv(os.path.join(AQUI, "comunas.csv"))
    lista = json.dumps([{"id": r.id, "n": r.nombre, "r": r.region, "p": int(r.pob)} for r in com.itertuples(index=False)], ensure_ascii=False)
    sugeridas = "".join(f'<button type="button" data-id="{r.id}">{r.nombre}</button>' for r in com.sort_values("pob", ascending=False).head(6).itertuples(index=False))

    franja = []
    if "aifs_g" in c:
        franja.append(f'<div><span class="v">{num(c["aifs_g"], 1)}<small> °C</small></span><p>{d("error medio")} de la mejor IA global ({d("AIFS")}) al pronosticar mañana, en 2026</p></div>')
    if "mejora_min" in c:
        franja.append(f'<div><span class="v">{num(c["mejora_min"], 0)}–{num(c["mejora_max"], 0)}<small> %</small></span><p>menos error con el {d("corrección por estación", "ajuste chileno")}, aprendido en 2025 y probado en 2026</p></div>')
    n_dmc = len(datos_estaciones_dmc())
    if n_dmc:
        franja.append(f'<div><span class="v">{n_est + n_dmc}</span><p>puntos de medición contra los que se verifica cada pronóstico: '
                      f'{n_est} aeródromos y {n_dmc} estaciones automáticas de la Dirección Meteorológica de Chile</p></div>')
    else:
        franja.append(f'<div><span class="v">{n_est}</span><p>aeródromos, de Arica a Punta Arenas, contra los que se mide cada pronóstico cuatro veces al día</p></div>')
    franja.append(f'<div><span class="v">{len(com)}</span><p>comunas con pronóstico a 48 horas y 15 días, con su margen de duda</p></div>')

    puertas = []
    if q:
        k = q["cuenta"]
        estado = (f'{k["aviso"]} en aviso y {k["atencion"]} en atención' if (k["aviso"] or k["atencion"]) else "todas en nivel bajo")
        puertas.append(f'<a href="quebradas.html"><span class="q">Quebradas de Santiago oriente</span><p>{q["n_quemadas"]} quebradas con laderas quemadas: {estado}.</p><span class="ir">Ver el mapa →</span></a>')
    puertas.append('<a href="aviso.html"><span class="q">Aviso para municipios</span><p>Cómo le llegaría a un equipo de emergencias lo que puede pasar en su comuna en 72 horas, con el mensaje corto listo. Ejemplo de producto.</p><span class="ir">Ver el ejemplo →</span></a>')
    puertas.append('<a href="envivo.html"><span class="q">En vivo</span><p>Rayos del satélite GOES-19 y lluvia medida en las estaciones, cada pocos minutos.</p><span class="ir">Ver ahora →</span></a>')
    if ev:
        corto = EVENTOS.get(ev["evento"], (ev["evento"], ev["evento"]))[1]
        puertas.append(f'<a href="eventos.html#{ev["evento"]}"><span class="q">¿Lo vieron venir?</span><p>En {corto}, la IA marcó lluvia 72 horas antes en {ev["aciertos"]} de los {ev["total"]} casos.</p><span class="ir">Ver los eventos →</span></a>')
    puertas.append('<a href="escenarios.html"><span class="q">Escenarios a 15 días</span><p>Probabilidad de tiempo de incendio por comuna y riesgos de faena en Collahuasi.</p><span class="ir">Ver escenarios →</span></a>')

    narr = (f'<details><summary>Por qué hacemos esto</summary><div class="body narrativa">{narr_html}</div></details>' if narr_html else '')
    datos_js = json.dumps({"est": est, "modelo": "AIFS", "navegar": True, "ficha": False}, ensure_ascii=False)
    html = f"""{head("Earth-2 Chile", "El pronóstico del tiempo de tu comuna, con su margen de duda a la vista y verificado todos los días contra lo que miden las estaciones de Chile. Datos abiertos.")}
<body>
{nav("resumen")}
<div class="wrap">
{aviso_oficial.html()}
{tormenta_vivo.html()}
{monitor_lluvia.aviso()}

<header class="hero">
  <div>
    <div class="eyebrow">Pronóstico del tiempo para Chile · verificado en público</div>
    <h1>El tiempo de tu comuna, con la duda a la vista y la prueba de cuánto acierta.</h1>
    <p class="lead">Combinamos los mejores modelos globales, los corregimos con lo que de verdad se mide en Chile y publicamos todos los días cuánto se equivocan.</p>
    <div class="buscar"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
      <input id="h-buscar" type="search" placeholder="Escribe tu comuna" autocomplete="off" aria-label="Buscar comuna" role="combobox" aria-controls="h-res" aria-expanded="false">
      <ul id="h-res" role="listbox" hidden></ul></div>
    <div class="sugeridas" aria-label="Comunas más pobladas">{sugeridas}</div>
  </div>
  <aside class="vivo" aria-live="polite" aria-label="El tiempo ahora">
    <div class="lugar" id="v-lugar">Santiago</div>
    <div class="v-cab"><div class="grande" id="v-temp">–</div><div class="cielo-txt" id="v-cielo"></div></div>
    <div class="mm" id="v-mm"></div>
    <div class="prox" id="v-prox"></div>
    <div class="fuente" id="v-fuente"></div>
    <a class="ir" id="v-ir" href="pronostico.html">Ver 48 horas y 15 días →</a>
  </aside>
</header>

<section class="banda-cifras" aria-label="Cifras principales">{''.join(franja)}</section>

<section class="sec-titulo"><div class="eyebrow">La prueba</div><h2>Por qué Chile necesita su propio pronóstico</h2>
  <p class="muted" style="max-width:62ch">El pronóstico global ve el país en cuadrados de 25 km: mezcla mar, valle y cordillera. Lo medimos todos los días, y así se ve.</p></section>
<div class="prueba">
  {zoom_pagina.seccion_portada()}
  <section class="card">
    <div class="sec-head"><h2>Dónde se equivoca más</h2>
    <p class="muted small">Error de la IA (AIFS) al pronosticar la temperatura de mañana, por aeródromo, en 2026. Cambia a "Corregido" para ver el ajuste chileno. Toca un punto.</p></div>
    <div class="controles"><fieldset class="selector"><legend class="eyebrow">Mostrar</legend>
      <label><input type="radio" name="estado" value="g" checked>Sin corregir</label>
      <label><input type="radio" name="estado" value="c">Corregido</label></fieldset></div>
    {mapa_svg(est)}
    {leyenda()}
    <p class="small"><a href="zona.html">Ver cada aeródromo y modelo en Tu zona →</a></p>
  </section>
</div>
{dmc_oficial.seccion()}

<section class="sec-titulo"><div class="eyebrow">Más</div><h2>Lo que también puedes ver</h2></section>
<nav class="puerta-mini" aria-label="Otras secciones">{''.join(puertas)}</nav>

{etapas()}

<p class="confianza"><span>Datos al {hora_chile(ahora)}</span><span>Se actualiza cuatro veces al día</span><span><a href="metodo.html">Cómo se calcula</a></span><span><a href="https://github.com/PanchoDigevo/earth2-chile-verificacion" rel="noopener">Código y datos abiertos</a></span></p>
{narr}
{aviso()}
{pie(ahora)}
</div>
<script>window.ZONA = {datos_js}; window.COMUNAS = {lista};</script>
{JS_MAPA}
{JS_PORTADA}
{zoom_pagina.JS_COMPARAR}
{JS_DEF}
</body>
</html>
"""
    return escribir("index.html", html)


# ---------- página: Tu zona ----------
def bloque_ultimos_dias(pts):
    """Comparación de los tres modelos con los datos del pipeline diario. Preliminar hasta cumplir DIAS_CONSOLIDADO."""
    if pts is None or pts.empty:
        return "", ""
    mae = lambda e: e.abs().mean()
    res = (pts.groupby(["modelo", "lead_h"]).agg(n=("t_err", "size"), t_bias=("t_err", "mean"), t_mae=("t_err", mae),
                                                 w_bias=("w_err", "mean"), w_mae=("w_err", mae)).reset_index().sort_values(["lead_h", "modelo"]))
    presentes = orden_diario(pts.modelo)
    leads = [set(res[res.modelo == m].lead_h) for m in presentes if m in ORDEN] or [set(res[res.modelo == m].lead_h) for m in presentes]
    comunes = set.intersection(*leads) if leads else set()
    lead = 24 if 24 in comunes else (max(comunes) if comunes else None)
    if lead is None:
        return "", ""
    dias = max(1, (pts.valid.max() - pts.valid.min()).days + 1)
    prelim = dias < DIAS_CONSOLIDADO
    cmp = {r.modelo: r for r in res[res.lead_h == lead].itertuples(index=False)}
    tarjetas = "".join(
        f'<div class="modelo"><div class="tipo">{meta(m)[1]} · {meta(m)[2]}</div><div class="nombre">{m}</div>'
        f'<div class="value">{num(cmp[m].t_mae, 1)}<small>°C</small></div><div class="foot">{entero(cmp[m].n)} comparaciones'
        f'{" · pocas todavía" if cmp[m].n < MIN_PARES else ""}</div></div>'
        for m in presentes if m in cmp)
    rotulo = (f'{chip("prelim")} Se consolida al cumplir {DIAS_CONSOLIDADO} días; mientras tanto, las cifras pueden cambiar bastante.'
              if prelim else "")
    bloque = f"""<section>
  <div class="sec-head"><h2>Últimos {dias} días</h2>
  <p class="muted">Lo mismo, con los pronósticos que el sistema verifica cada día desde el {fecha(pts.valid.min())}: error medio de la temperatura a {lead} h de {d("plazo")}, todas las estaciones juntas.</p></div>
  <div class="prelim-bloque"><p class="small">{rotulo}</p><div class="modelos">{tarjetas}</div></div>
</section>"""

    # tablas técnicas: por plazo y por corrida
    t_max = max(4.0, math.ceil(res.t_mae.max() + 0.01)); w_max = max(4.0, math.ceil(res.w_mae.max() + 0.01))
    filas = []
    for ld, grupo in res.groupby("lead_h", sort=True):
        grupo = grupo.set_index("modelo").reindex([m for m in presentes if m in grupo.modelo.values])
        mejor = grupo.t_mae.idxmin() if len(grupo) > 1 else None
        for i, (m, r) in enumerate(grupo.iterrows()):
            nt = nivel(r.t_mae)
            celda = f"<td class='l num plazo' rowspan='{len(grupo)}'>{int(ld)} h</td>" if i == 0 else ""
            filas.append(f"<tr class='{'sep' if i == 0 else ''}'>{celda}<td class='l modelo-nombre'>{m}</td><td class='num'>{entero(r.n)}</td>"
                         f"<td class='medida'><span class='medida-in'>{barra(r.t_mae, t_max, nt)}<span class='num{' mejor' if m == mejor else ''}'>{num(r.t_mae, 2, ' °C')}</span></span></td>"
                         f"<td class='num'>{signo(r.t_bias, 2, ' °C')}</td><td class='num'>{num(r.w_mae, 2, ' m/s')}</td></tr>")
    por_run = pts.pivot_table(index="run", columns="modelo", values="t_err", aggfunc=mae).sort_index().tail(20)
    filas_r = "".join(f"<tr><td class='l num'>{hora_chile(pd.Timestamp(run))}</td>" +
                      "".join(f"<td class='num'>{num(fila.get(m), 2, ' °C')}</td>" for m in presentes) + "</tr>"
                      for run, fila in por_run.iterrows())
    tecnico = f"""<details><summary>Para técnicos: error por plazo y por corrida</summary><div class="body">
  <p class="small muted">Datos del pipeline diario ({entero(len(pts))} comparaciones desde el {fecha(pts.valid.min())}). {d("Sesgo")} negativo: el modelo pronostica más frío de lo observado. Viento a 10 m.</p>
  <div class="tabla"><table><thead><tr><th class="l">Plazo</th><th class="l">Modelo</th><th>Comparaciones</th><th>Error temp.</th><th>Sesgo temp.</th><th>Error viento</th></tr></thead><tbody>{''.join(filas)}</tbody></table></div>
  <p class="small muted">Últimas corridas: error medio de cada una, todos los plazos y estaciones juntos.</p>
  <div class="tabla"><table><thead><tr><th class="l">Corrida</th>{''.join(f'<th>{m}</th>' for m in presentes)}</tr></thead><tbody>{filas_r}</tbody></table></div>
</div></details>"""
    return bloque, tecnico


def lluvia_js(ll):
    return {"desde": fecha(ll["desde"]), "umbral": num(ll["umbral"], 0), "hora": ll["hora"]} if ll else None


def tabla_lluvia(ll):
    """Tu zona: lluvia medida frente a pronosticada en cada aeródromo (la llena el JS según el modelo elegido)."""
    if not ll:
        return ""
    return f"""<section id="lluvia">
  <div class="sec-head"><h2>La lluvia en cada aeródromo</h2>
  <p class="muted">Modelo <strong data-modelo-txt>AIFS</strong>. Desde el {fecha(ll["desde"])}: días comparados, días en que el pluviómetro de la DMC midió {num(ll["umbral"], 0)} mm o más, cuántos de ellos avisó el modelo el día anterior, días en que anunció lluvia que no cayó y su {d("error medio")} en milímetros por día. De norte a sur; toca una fila para ver su ficha.</p></div>
  <div class="prelim-bloque"><p class="small">{chip("prelim") + f" {ll['n_dias']} días de datos; se consolida al cumplir {DIAS_CONSOLIDADO} días." if ll["n_dias"] < DIAS_CONSOLIDADO else f"{ll['n_dias']} días de datos."} Detalle en <a href="metodo.html#lluvia-mm">Método</a>.</p>
  <div class="tabla"><table id="tabla-lluvia"><thead><tr><th class="l">Aeródromo</th><th>Días</th><th>Con lluvia</th><th>Avisados</th><th>Falsas alarmas</th><th>Error medio</th></tr></thead><tbody></tbody></table></div></div>
</section>"""


def pagina_zona(est, pts, ahora, ll=None, dmc=None):
    c = cifras_portada(est)
    inicial = c["ejemplo"]["icao"] if "ejemplo" in c else (est[0]["icao"] if est else "")
    opciones = "".join(f'<option value="{e["icao"]}">{e["nombre"]} · {e["region"]}</option>' for e in est)
    ultimos, tecnico = bloque_ultimos_dias(pts)
    dmc = dmc or []
    todas = est + dmc
    datos_js = json.dumps({"est": todas, "modelo": "AIFS", "navegar": False, "ficha": True, "inicial": inicial, "lluvia": lluvia_js(ll)}, ensure_ascii=False)
    selector_red = (f'<fieldset class="selector"><legend class="eyebrow">Red</legend>'
                    f'<label><input type="radio" name="red" value="aero" checked>Aeródromos <span class="muted">{len(est)}</span></label>'
                    f'<label><input type="radio" name="red" value="dmc">Estaciones DMC <span class="muted">{len(dmc)}</span></label></fieldset>') if dmc else ""
    html = f"""{head("Tu zona · Earth-2 Chile", "Elige un aeródromo de Chile y mira cuánto se equivocan los modelos de pronóstico al predecir la temperatura de mañana, con y sin corrección local.")}
<body>
{nav("zona")}
<div class="wrap">
{aviso_oficial.html()}
{tormenta_vivo.html()}

<header>
  <div class="eyebrow">Tu zona</div>
  <h1>¿Cuánto se equivoca el pronóstico donde vives?</h1>
  <p class="lead">Elige {"un aeródromo o una de las " + str(len(dmc)) + " estaciones automáticas de la Dirección Meteorológica de Chile" if dmc else "un aeródromo"} en la lista o en el mapa. Las cifras son el {d("error medio")} de la temperatura pronosticada para el día siguiente, durante 2026, sin corregir y con la {d("corrección por estación")}.{" Más abajo, la lluvia pronosticada frente a la que midió el pluviómetro de cada aeródromo." if ll else ""}</p>
</header>

<section class="card">
  <div class="controles">
    {selector_red}
    <label for="estacion" class="eyebrow" data-red-txt data-aero="Aeródromo" data-dmc="Estación">Aeródromo</label> <select id="estacion">{opciones}</select>
    <fieldset class="selector"><legend class="eyebrow">Modelo</legend>
      <label><input type="radio" name="modelo" value="AIFS" checked>AIFS <span class="muted">IA</span></label>
      <label><input type="radio" name="modelo" value="IFS">IFS <span class="muted">físico</span></label>
      <label><input type="radio" name="modelo" value="GFS">GFS <span class="muted">físico</span></label></fieldset>
    <fieldset class="selector"><legend class="eyebrow">Mostrar</legend>
      <label><input type="radio" name="estado" value="g" checked>Sin corregir</label>
      <label><input type="radio" name="estado" value="c">Corregido</label></fieldset>
  </div>
  <div class="zona">
    <div>{mapa_svg(todas)}{leyenda()}</div>
    <div class="card ficha" id="ficha" aria-live="polite"><p class="muted">Elige un aeródromo.</p></div>
  </div>
</section>

<section>
  <div class="sec-head"><h2 data-red-txt data-aero="Todos los aeródromos, de mayor a menor error" data-dmc="Todas las estaciones de la DMC, de mayor a menor error">Todos los aeródromos, de mayor a menor error</h2>
  <p class="muted">Modelo <strong id="tabla-modelo">AIFS</strong>, error medio a 24 h en 2026. Toca una fila para ver su ficha.</p></div>
  <div class="card tabla"><table id="tabla-est"><thead><tr><th class="l" data-red-txt data-aero="Aeródromo" data-dmc="Estación">Aeródromo</th><th>Sin corregir</th><th>Corregido</th><th>Cambio</th><th class="l">Nivel</th></tr></thead><tbody></tbody></table></div>
</section>

{tabla_lluvia(ll)}

{cambio.seccion(est)}

{ultimos}

{tecnico}

{aviso()}
{pie(ahora)}
</div>
<script>window.ZONA = {datos_js};</script>
{JS_MAPA}
{JS_DEF}
</body>
</html>
"""
    return escribir("zona.html", html)


def render_site(pts):
    pts = pts.copy()
    if "modelo" not in pts.columns:
        pts.insert(0, "modelo", "AIFS")
    pts["modelo"] = pts["modelo"].fillna("AIFS")
    pts["run"] = pd.to_datetime(pts["run"])
    pts["valid"] = pd.to_datetime(pts["valid"])
    ahora = pd.Timestamp.now("UTC")
    est = datos_estaciones()
    dmc = datos_estaciones_dmc()
    ll = datos_lluvia(est)
    kb1 = pagina_resumen(est, ahora, ll)
    kb2 = pagina_zona(est, pts, ahora, ll, dmc)
    print(f"site/index.html ({kb1} KB) y site/zona.html ({kb2} KB) listos: {len(est)} aeródromos consolidados, "
          f"{len(pts)} comparaciones del pipeline diario" + (f", lluvia en {ll['n_est']} aeródromos" if ll else ", sin lluvia medida"))
    try:                                     # Eventos y Método se regeneran con los resultados guardados
        import sys
        sys.path.insert(0, os.path.join(AQUI, "..", "historico"))
        import render_historico
        render_historico.desde_csv()
        import envivo_pagina                 # pestaña En vivo: armazón; los datos los lee el navegador
        print(f"site/envivo.html ({envivo_pagina.pagina(head, escribir, ahora)} KB) listo")
        print(f"site/pronostico.html ({pronostico_pagina.pagina(head, escribir, est, pts, ahora)} KB) listo")
        import aviso_pagina                  # Aviso: cómo le llegaría el aviso de impacto a un municipio (ejemplo)
        print(f"site/aviso.html ({aviso_pagina.pagina(head, escribir, ahora)} KB) listo")
        import gemelo_pagina                 # Gemelo: un lugar con su cámara, ahora, viene, escenarios y simulador
        print(f"site/gemelo.html ({gemelo_pagina.pagina(head, escribir, ahora)} KB) listo")
        import zoom_pagina                   # "Por qué 4 km": antes y después de una tormenta real
        kb = zoom_pagina.pagina(head, escribir, ahora)
        print(f"site/zoom.html ({kb} KB) listo" if kb else "site/zoom.html: faltan las imágenes (antes-despues.yml)")
    except Exception as e:
        print("AVISO: no se regeneraron Eventos y Método:", e)


if __name__ == "__main__":
    ruta = os.path.join(AQUI, "data", "verif_puntos.csv")
    render_site(pd.read_csv(ruta, parse_dates=["run", "valid"]))

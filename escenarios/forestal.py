"""Sección "Zona forestal del centro-sur" de la pestaña Escenarios (escenarios.html#forestal).

Dos partes:
  - Las próximas dos semanas en las comunas forestales de Maule a Los Ríos: con los 50 escenarios de AIFS-ENS
    (site/datos/escenarios_15d.json), el día más probable de tiempo de incendio, calor, viento fuerte y tormenta.
    Nueva Aldea (Ránquil) va destacada.
  - La prueba hacia atrás del verano 2025-2026 (hindcast/incendio_forestal/resumen.json, de extraer.py y juntar.py):
    qué pronosticaban IFS y AIFS antes de los incendios del 16 al 18 de enero de 2026 y, en todos los días del
    verano, cuántas veces acertaron y cuántas dieron falsa alarma con la regla 30-30-30."""
import datetime as dt, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "verificacion"))
from comun import MESES, num   # noqa: E402

DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
LUGAR = {"id": "Q56125", "nombre": "Nueva Aldea", "comuna": "Ránquil", "hind": "NALDEA"}
COMUNAS = [   # de norte a sur; comunas con plantaciones o plantas de la industria forestal
    ("Maule", ["Q3862", "Q14490", "Q13042", "Q3749"]),                      # Constitución, Licantén, Empedrado, Cauquenes
    ("Ñuble", ["Q56125", "Q56109", "Q3807", "Q56115", "Q51048", "Q200963", "Q51119"]),   # Ránquil, Quillón, Coelemu, Quirihue, Ninhue, Treguaco, Portezuelo
    ("Biobío", ["Q51093", "Q200934", "Q13048", "Q13079", "Q187974", "Q3632", "Q3892", "Q16909", "Q3753", "Q23660283",
                "Q201050", "Q3678", "Q51039", "Q51036", "Q187961"]),         # Penco, Tomé, Florida, Hualqui, Santa Juana, Arauco, Curanilahue, Los Álamos, Cañete, Lebu, Yumbel, Cabrero, Nacimiento, Mulchén, Santa Bárbara
    ("La Araucanía", ["Q3843", "Q23660240", "Q51602", "Q16914", "Q13063"]),  # Collipulli, Angol, Purén, Lumaco, Galvarino
    ("Los Ríos", ["Q16922", "Q23660540"]),                                  # Mariquina, Valdivia
]
CASOS = [("incendio_alta", "Tiempo de incendio", "alta o crítica"), ("calor", "Calor", "32 °C o más"),
         ("viento50", "Viento fuerte", "50 km/h o más"), ("tormenta", "Tormenta posible", "rayos")]

CSS = """
.forestal{display:grid;gap:14px}
.forestal .lugar{border:1px solid var(--accent);border-radius:var(--radius);padding:14px 16px;background:var(--surface);display:grid;gap:8px}
.forestal .lugar h3{margin:0;font-family:var(--font-display);font-size:20px}
.forestal .casos4{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.forestal .casos4 div{border:1px solid var(--line);border-radius:8px;padding:8px 10px;display:grid;gap:2px}
.forestal .casos4 .k{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600}
.forestal .casos4 .v{font-family:var(--font-display);font-size:24px;font-weight:600;line-height:1.1}
.forestal .casos4 .d{font-size:13px;color:var(--muted)}
.forestal table.fo{border-collapse:separate;border-spacing:2px;width:100%;font-size:14px}
.forestal table.fo th{font:600 12px var(--font-body);color:var(--muted);text-align:center;padding:3px;white-space:nowrap}
.forestal table.fo th.l,.forestal table.fo td.l{text-align:left;color:var(--fg);font:600 14px var(--font-body);white-space:nowrap;padding-right:8px;background:none;outline:none}
.forestal table.fo tr.reg td{font:600 12px var(--font-body);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding-top:10px;background:none;outline:none;text-align:left}
.forestal table.fo td{font:12.5px var(--font-data);text-align:center;border-radius:4px;padding:6px 4px;min-width:64px;color:var(--fg);
  background:color-mix(in srgb,var(--p-critica) calc(var(--p) * 0.55%),var(--surface));outline:1px solid var(--line-soft)}
.forestal table.fo td.bajo{color:var(--muted)}
.forestal table.fo tr.yo td.l{color:var(--accent)}
.forestal table.fo td.ir{background:none;outline:none;min-width:0}
.forestal .ch{display:inline-block;font:600 12px var(--font-data);padding:1px 7px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}
.forestal .ch.p2{background:color-mix(in srgb,var(--p-alta) 35%,var(--surface));border-color:var(--p-alta)}
.forestal .ch.p3{background:color-mix(in srgb,var(--p-critica) 40%,var(--surface));border-color:var(--p-critica)}
.forestal table.ev{font-size:14px}
.forestal table.ev td,.forestal table.ev th{padding:6px 8px;white-space:nowrap}
.forestal .grande{font-family:var(--font-display);font-size:22px;font-weight:600}
"""


def corta(iso):
    f = dt.date.fromisoformat(iso)
    return f"{DIAS[f.weekday()]} {f.day} {MESES[f.month - 1]}"


def maximo(c, caso, fechas, hoy):
    serie = c["p"].get(caso) or []
    mejor = (0, None)
    for i, p in enumerate(serie):
        if p is not None and fechas[i] >= hoy and p > mejor[0]:
            mejor = (p, fechas[i])
    return mejor


def proximas(E):
    hoy = (dt.datetime.utcnow() - dt.timedelta(hours=4)).date().isoformat()   # el día en Chile
    fechas, com = E["fechas"], E["comunas"]
    c = com.get(LUGAR["id"])
    tarjeta = ""
    if c:
        celdas = []
        for k, nombre, regla in CASOS:
            p, f = maximo(c, k, fechas, hoy)
            celdas.append(f"<div><span class='k'>{nombre}</span><span class='v'>{num(p, 0)} %</span>"
                          f"<span class='d'>{('el ' + corta(f)) if f and p >= 1 else 'ningún día'} · {regla}</span></div>")
        tarjeta = (f"<div class='lugar'><div class='eyebrow'>Lugar destacado</div><h3>{LUGAR['nombre']}, comuna de {LUGAR['comuna']} (Ñuble)</h3>"
                   f"<p class='small muted' style='margin:0'>Lo más probable en los próximos 15 días, en porcentaje de los {E['miembros']} escenarios, en el cuadrado de 25 km de la comuna. "
                   f"<a href='aviso.html#c={LUGAR['id']}'>Ver el aviso de 72 horas →</a></p><div class='casos4'>{''.join(celdas)}</div></div>")
    filas = []
    for region, ids in COMUNAS:
        filas.append(f"<tr class='reg'><td colspan='{len(CASOS) + 2}'>{region}</td></tr>")
        for q in ids:
            c = com.get(q)
            if not c:
                continue
            tds = []
            for k, nombre, _ in CASOS:
                p, f = maximo(c, k, fechas, hoy)
                tds.append(f"<td class='{'bajo' if p < 10 else ''}' style='--p:{p:.0f}' title='{nombre}: {num(p, 0)} % de los escenarios{(' el ' + corta(f)) if f else ''}'>"
                           f"{num(p, 0)} %<br><span class='small muted'>{corta(f)[:-4] if f and p >= 10 else '&nbsp;'}</span></td>")
            filas.append(f"<tr class='{'yo' if q == LUGAR['id'] else ''}'><td class='l'>{c['n']}</td>{''.join(tds)}<td class='ir'><a href='aviso.html#c={q}' class='small'>Aviso</a></td></tr>")
    cab = "".join(f"<th>{n}<br><span style='font-weight:400'>{r}</span></th>" for _, n, r in CASOS)
    tabla = (f"<div class='tabla'><table class='fo' aria-label='Probabilidad máxima de cada riesgo en los próximos 15 días, por comuna forestal'>"
             f"<thead><tr><th class='l'>Comuna</th>{cab}<th></th></tr></thead><tbody>{''.join(filas)}</tbody></table></div>")
    return tarjeta, tabla


def chip(n):
    return f"<span class='ch p{n if n >= 2 else 0}'>{n} de 3</span>"


def prueba(R):
    if not R:
        return "<p class='small muted'>La prueba hacia atrás del verano 2025-2026 se está calculando.</p>"
    u = R["umbrales"]
    ev = {e["id"]: e for e in R["eventos"]}
    nom = R["nombres"]

    def tabla_evento(pid):
        e = ev.get(pid)
        if not e:
            return ""
        filas = []
        for x in e["dias"]:
            o = x.get("obs")
            med = (f"{chip(o['partes'])} <span class='small muted'>{num(o['t'], 0)} °C · {num(o['hr'], 0)} % · {num(o['v'], 0)} km/h</span>" if o else "<span class='muted'>sin dato</span>")
            fcs = []
            for mod in ("IFS", "AIFS"):
                for da in ("3", "2", "1"):
                    y = x["fc"].get(mod, {}).get(da)
                    fcs.append(f"<td>{chip(y['partes'])}<br><span class='small muted'>{num(y['t'], 0)}° · {num(y['hr'], 0)} % · {num(y['v'], 0)}</span></td>" if y else "<td class='muted'>–</td>")
            filas.append(f"<tr><td class='l'>{corta(x['fecha'])}</td><td>{med}</td>{''.join(fcs)}</tr>")
        donde = nom.get(e["cerca"] or pid, "")
        return (f"<h3 style='margin:8px 0 4px'>{e['nombre']}</h3><p class='small muted' style='margin:0 0 6px'>Medido en {donde}. Pronóstico en el cuadrado de 25 km del lugar: partes de la regla que se cumplen y, debajo, temperatura, humedad y viento (km/h) a las 15 h.</p>"
                f"<div class='tabla'><table class='ev'><thead><tr><th class='l' rowspan='2'>Día</th><th rowspan='2'>Medido</th><th colspan='3'>IFS, días antes</th><th colspan='3'>AIFS (IA), días antes</th></tr>"
                f"<tr><th>3</th><th>2</th><th>1</th><th>3</th><th>2</th><th>1</th></tr></thead><tbody>{''.join(filas)}</tbody></table></div>")

    filas = []
    for mod in ("IFS", "AIFS"):
        for p in sorted([x for x in R["prueba"] if x["modelo"] == mod], key=lambda x: x["dias_antes"]):
            a = p["alta"]; hubo = a["aciertos"] + a["perdidas"]; marco = a["aciertos"] + a["falsas"]
            det = f"{num(100 * a['aciertos'] / hubo, 0)} %" if hubo else "–"
            fa = f"{num(100 * a['falsas'] / marco, 0)} %" if marco else "–"
            filas.append(f"<tr><td class='l'>{'AIFS (IA)' if mod == 'AIFS' else mod}</td><td>{p['dias_antes'] if p['dias_antes'] else 'el mismo día'}</td><td>{p['n']}</td>"
                         f"<td>{hubo}</td><td>{a['aciertos']} <span class='muted'>({det})</span></td><td>{a['falsas']} <span class='muted'>({fa} de lo marcado)</span></td>"
                         f"<td>{num(p['err_t'], 1)} °C · {num(p['err_hr'], 0)} % · {num(p['err_v'], 0)} km/h</td></tr>")
    estaciones = ", ".join(v for k, v in nom.items() if k.startswith("D"))
    return f"""<p>Del 16 al 18 de enero de 2026 los incendios del Biobío y Ñuble arrasaron Lirquén y parte de Penco y llegaron a las afueras de Concepción. Antes hubo días de calor, aire seco y viento. ¿Lo veían venir los pronósticos? Abajo, lo que daban IFS (el modelo físico de ECMWF) y AIFS (su modelo de IA) con 1, 2 y 3 días de anticipación, contra lo medido por la DMC. Con la misma regla 30-30-30 de todo el sitio, sin ajustarla a este evento.</p>
{tabla_evento(LUGAR["hind"])}
{tabla_evento("LIRQUEN")}
<h3 style="margin:12px 0 4px">Todo el verano, no solo el evento</h3>
<p class="small muted" style="margin:0 0 6px">Un aviso sirve si marca los días peligrosos sin sonar todos los días. Del {corta(R['desde'])} 2025 al {corta(R['hasta'])} 2026, cada día y en cada estación ({estaciones}): ¿se midieron a las 15 h al menos dos de las tres partes de la regla (condición alta), y el pronóstico lo había marcado?</p>
<div class="tabla"><table class="ev"><thead><tr><th class="l">Modelo</th><th>Días antes</th><th>Días probados</th><th>Días con condición alta medida</th><th>Marcados a tiempo</th><th>Falsas alarmas</th><th>Error medio (temp. · humedad · viento)</th></tr></thead><tbody>{''.join(filas)}</tbody></table></div>
<details><summary>Cómo se hizo y qué no dice</summary><div class="body">
<p>Pronósticos: corrida de 00 UTC de IFS y AIFS (archivo abierto de ECMWF en AWS), punto de grilla de 0,25° (unos 25 km) más cercano. Medido: estaciones automáticas de la DMC a las 18 UTC (15 h de Chile en verano). Regla 30-30-30 de CONAF: {num(u['t'], 0)} °C o más, {num(u['hr'], 0)} % de humedad o menos y {num(u['v'], 0)} km/h de viento o más. Condición alta: dos de las tres partes; aquí no se exige la racha de días sin lluvia que pide Escenarios, porque las mediciones guardadas no traen lluvia (en pleno verano casi siempre se cumple).</p>
<p>Lo que no dice: el tiempo propicio no enciende un incendio; la mayoría parte por causa humana. El indicador dice cuándo un foco se propagaría rápido, no dónde habrá uno. Se mira una sola hora del día, y el cuadrado de 25 km no ve el viento de quebradas ni el estado del combustible. En la costa, el cuadrado incluye mar y queda más fresco y húmedo que tierra adentro. Nueva Aldea no tiene estación propia: se compara con San Nicolás, a unos 27 km. Los pronósticos y mediciones de cada día están en <a href="https://github.com/PanchoDigevo/earth2-chile-verificacion/tree/main/hindcast/incendio_forestal">hindcast/incendio_forestal</a>.</p>
</div></details>"""


def bloque(E):
    if not E:
        return ""
    try:
        R = json.load(open(os.path.join(AQUI, "..", "hindcast", "incendio_forestal", "resumen.json"), encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        R = None
    tarjeta, tabla = proximas(E)
    return f"""<section class="sec-head" id="forestal"><h2>Zona forestal del centro-sur</h2><p>De Constitución a Mariquina: tiempo de incendio, calor, viento fuerte y tormentas (rayos) en las próximas dos semanas, comuna por comuna, y una prueba hacia atrás con los incendios de enero de 2026.</p></section>
<div class="forestal">
{tarjeta}
<section class="card"><p class="small muted" style="margin:0 0 6px">El día más probable de cada riesgo en los próximos 15 días y el porcentaje de los {E['miembros']} escenarios que lo dan. Tiempo de incendio: al menos dos partes de la regla 30-30-30 tras 5 días sin lluvia, o las tres. Tormenta: chubasco convectivo de 2 mm o más, indicio de rayos.</p>{tabla}</section>
<section class="card"><div class="eyebrow">Prueba hacia atrás · enero de 2026</div>{prueba(R)}</section>
</div>"""

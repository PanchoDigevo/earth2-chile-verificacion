"""Pestaña Aviso: cómo se vería el aviso de impacto que recibe un equipo municipal de emergencias, para cualquiera de las
345 comunas, armado con los datos que el sitio ya publica. Es un ejemplo de producto: este sitio no emite alertas.

Fuentes (todas se leen en el navegador):
  datos/escenarios_15d.json   probabilidad de cada caso del catálogo en los 50 escenarios de AIFS-ENS, por comuna y día
  datos/pronostico_48h.json   ambiente de tormentas a 72 h (tr72, tormentas_gfs.py) y el error local (est.g, est.c)
  quebradas/indicador.json    nivel del indicador de flujo de detritos de cada quebrada quemada (solo Santiago oriente)
  avisos_vigentes.json        avisos, alertas y alarmas oficiales de la DMC (aviso_oficial.py), siempre arriba y enlazados

Nivel de cada riesgo en las próximas 72 horas: «aviso de impacto» si el caso aparece en al menos AVISO % de los
escenarios algún día; «atención» desde ATENCION %. Las tormentas (ambiente a 72 h) llegan a lo más a «atención», como en
Pronóstico: es un ambiente, no un lugar exacto. Las quebradas usan el nivel de su propio indicador. Los umbrales son
reglas de producto, publicadas en la página; con cada municipio se ajustan, nunca con un evento raro."""
import json
import aviso_oficial
from comun import JS_DEF, aviso, d, nav, pie

AVISO, ATENCION = 60, 30            # % de los 50 escenarios, algún día de las próximas 72 h
INICIAL = "Q14484"                  # Las Condes: tiene quebradas quemadas, el caso más completo para mostrar

# Familias del catálogo de escenarios (de menos a más severo): de cada familia se muestra solo el caso más severo que
# llega a «atención». Lo que puede pasar y lo que se puede hacer, en lenguaje de equipo municipal.
FAMILIAS = [
    {"casos": ["helada", "helada_fuerte", "frio"], "titulo": "Frío",
     "impacto": "Hielo en calles y caminos de altura, cañerías congeladas y daño en cultivos; riesgo para personas en situación de calle y adultos mayores.",
     "accion": "Activar albergues y rondas para personas en situación de calle, avisar a agricultores y revisar la sal o maquinaria para caminos con hielo."},
    {"casos": ["calor", "calor_extremo"], "titulo": "Calor",
     "impacto": "Golpe de calor en adultos mayores, niños y trabajadores al aire libre; más consumo de agua y de electricidad.",
     "accion": "Abrir puntos de hidratación y espacios frescos, mover el trabajo en terreno a la mañana y contactar a adultos mayores que viven solos."},
    {"casos": ["lluvia20", "lluvia40"], "titulo": "Lluvia fuerte",
     "impacto": "Anegamientos en pasos bajos y sumideros; en laderas quemadas, posibles flujos de barro y piedras por las quebradas.",
     "accion": "Limpiar sumideros y rejillas, dejar cuadrillas de turno, revisar cauces y quebradas y preparar el cierre de pasos bajos."},
    {"casos": ["viento50", "viento70"], "titulo": "Viento fuerte",
     "impacto": "Caída de árboles y ramas, techos sueltos y cortes de luz.",
     "accion": "Dejar cuadrillas de poda y despeje de turno, coordinar con la distribuidora eléctrica y revisar estructuras de eventos al aire libre."},
    {"casos": ["nieve", "nieve10"], "titulo": "Nieve",
     "impacto": "Cortes de caminos de altura, sobrecarga de techos y localidades aisladas.",
     "accion": "Dejar maquinaria lista para los caminos de altura y avisar a las localidades que pueden quedar aisladas."},
    {"casos": ["incendio_alta", "incendio"], "titulo": "Tiempo de incendio",
     "impacto": "Si parte un incendio, se propaga rápido (calor, aire seco y viento juntos).",
     "accion": "Patrullaje preventivo en zonas de interfaz, coordinar con CONAF y Bomberos y recordar la prohibición de quemas."},
]
TORMENTA = {"titulo": "Tormentas",
            "impacto": "Chubascos con granizo y rayos, anegamientos súbitos y cortes de luz, en lugares difíciles de anticipar. Con vegetación seca, los rayos que caen con poca lluvia pueden encender incendios en bosques, plantaciones y pastizales.",
            "accion": "Revisar eventos al aire libre y, ese día, seguir los rayos en vivo para reaccionar con minutos de margen; en zonas con vegetación, avisar a las brigadas de incendio para que vigilen dónde caen."}
QUEBRADAS = {"titulo": "Quebradas quemadas",
             "impacto": "Flujo de detritos (barro y piedras) por las quebradas con laderas quemadas si la lluvia se concentra en pocas horas.",
             "accion": "Revisar las salidas de las quebradas, avisar a los vecinos de los conos de deyección y preparar cortes de tránsito."}

CSS = """
.av-buscar{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.av-buscar input{font:16px var(--font-body);padding:9px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--fg);min-width:min(320px,100%)}
.av-sug{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.av-sug button{font:600 13px var(--font-body);padding:5px 10px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--fg);cursor:pointer}
.av-sug button:hover{border-color:var(--accent)}
.boletin{border:1px solid var(--line);border-top:8px solid var(--bueno);border-radius:var(--radius);background:var(--surface);padding:18px 20px;display:grid;gap:14px}
.boletin.atencion{border-top-color:var(--medio)} .boletin.aviso{border-top-color:var(--alto)}
.boletin .marca-ej{font:600 12px var(--font-body);letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.boletin h2{margin:0;font-size:24px}
.boletin .meta{color:var(--muted);font-size:14px;margin:0}
.av-nivel{display:inline-block;font:700 13px var(--font-body);letter-spacing:.04em;text-transform:uppercase;border-radius:6px;padding:3px 9px;
  background:var(--bueno);color:#fff;margin-right:8px;vertical-align:middle}
.av-nivel.atencion{background:var(--medio);color:#1a1a1a} .av-nivel.aviso{background:var(--alto);color:#fff}
.av-frase{font-size:18px;max-width:70ch;margin:0}
.av-items{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.av-items li{border:1px solid var(--line-soft,var(--line));border-left:5px solid var(--medio);border-radius:8px;padding:10px 14px;display:grid;gap:4px}
.av-items li.aviso{border-left-color:var(--alto)}
.av-items .tt{font-weight:600;font-size:16px}
.av-items .pr{font-size:14px;color:var(--muted)}
.av-items p{margin:0;max-width:78ch;font-size:15px}
.av-items .k{color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.04em;margin-right:4px}
.av-dias{display:flex;gap:4px;flex-wrap:wrap;margin:2px 0}
.av-dias span{font:12px var(--font-data);padding:2px 7px;border-radius:5px;border:1px solid var(--line)}
.av-dias span.a{background:color-mix(in srgb,var(--medio) 25%,var(--surface))} .av-dias span.v{background:color-mix(in srgb,var(--alto) 25%,var(--surface))}
.av-corto{display:grid;gap:8px}
.av-corto pre{white-space:pre-wrap;font:15px/1.45 var(--font-body);background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:0;max-width:60ch}
.av-corto button{justify-self:start;font:600 14px var(--font-body);padding:7px 14px;border-radius:8px;border:1px solid var(--accent);background:var(--surface);color:var(--accent);cursor:pointer}
.av-luego{font-size:15px;margin:0}
"""

JS = r"""<script>
(function(){
  const A = window.AVISO, $ = id => document.getElementById(id);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const n = (v, dd) => v == null || isNaN(v) ? '–' : Number(v).toLocaleString('es-CL', {maximumFractionDigits: dd || 0, minimumFractionDigits: dd || 0});
  const DIA = ['dom','lun','mar','mié','jue','vie','sáb'], MES = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
  const dia = f => { const x = new Date(f + 'T12:00'); return `${DIA[x.getDay()]} ${x.getDate()}`; };
  const y = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' y ' + l[l.length - 1] : (l[0] || '');
  const hoyISO = () => new Date().toLocaleDateString('sv-SE', {timeZone: 'America/Santiago'});
  async function j(u) { try { const r = await fetch(u + (u.includes('?') ? '&' : '?') + 't=' + Math.floor(Date.now() / 3e5)); return r.ok ? await r.json() : null; } catch (e) { return null; } }
  let E = null, P = null, Q = null, sel = null;
  const NOMBRES = {};

  function niveles(p, i0) {
    // máximo de las próximas 72 h (3 días desde hoy) y los días que pasan cada umbral
    const tres = p.slice(i0, i0 + 3), max = Math.max(0, ...tres);
    const dias = tres.map((v, k) => ({f: E.fechas[i0 + k], p: v, nv: v >= A.aviso ? 'v' : v >= A.atencion ? 'a' : ''}));
    return {max, dias, nivel: max >= A.aviso ? 'aviso' : max >= A.atencion ? 'atencion' : ''};
  }
  const caso = id => E.escenarios.find(e => e.id === id) || {nombre: id, regla: ''};

  function riesgos(id) {
    const c = E && E.comunas[id], out = [], luego = [];
    if (!c) return {out, luego};
    const hoy = hoyISO(); let i0 = E.fechas.indexOf(hoy); if (i0 < 0) i0 = 0;
    for (const f of A.familias) {
      let mejor = null;
      for (const k of f.casos) { const p = c.p[k]; if (!p) continue; const r = niveles(p, i0); if (r.nivel) mejor = {k, ...r}; }
      if (mejor) out.push({...f, ...mejor, caso: caso(mejor.k), titulo: caso(mejor.k).nombre});
      else {                                   // más adelante (días 4 a 15): solo lo que llega a «atención»
        for (const k of f.casos.slice().reverse()) { const p = c.p[k]; if (!p) continue; const rest = p.slice(i0 + 3);
          const m = Math.max(0, ...rest); if (m >= A.atencion) { luego.push(`${caso(k).nombre.toLowerCase()} (${n(m)} % el ${dia(E.fechas[i0 + 3 + rest.indexOf(m)])})`); break; } }
      }
    }
    // tormentas: ensamble (chubasco convectivo) y ambiente de GFS a 72 h; a lo más «atención»
    const pt = c.p.tormenta ? niveles(c.p.tormenta, i0) : null, tr = (P && P.comunas[id] && P.comunas[id].tr72) || [];
    if ((pt && pt.nivel) || tr.length) {
      const cuando = y(tr.map(t => t.desde === t.hasta ? `${dia(t.f)} hacia las ${t.hasta} h` : `${dia(t.f)} entre las ${t.desde} y las ${t.hasta} h`));
      const ens = pt && pt.nivel;               // el ensamble solo cuenta si él mismo llega a «atención»
      out.push({...A.tormenta, nivel: 'atencion', max: ens ? pt.max : null, dias: ens ? pt.dias : [], caso: caso('tormenta'), gfs: cuando,
                gfsDias: [...new Set(tr.map(t => dia(t.f)))], fuerte: tr.some(t => t.n >= 2)});
    }
    // quebradas quemadas de la comuna (indicador de flujo de detritos)
    const nom = (c.n || '').toLowerCase();
    const qs = Q ? Q.cuencas.filter(q => q.nivel !== 'sin_quema' && (A.qcomunas[q.id] || '').toLowerCase().split(' / ').includes(nom)) : [];
    if (qs.length) {
      const peor = qs.some(q => q.nivel === 'aviso') ? 'aviso' : qs.some(q => q.nivel === 'atencion') ? 'atencion' : '';
      const umbral = Math.min(...qs.map(q => q.mm_atencion).filter(v => v != null));
      if (peor) out.push({...A.quebradas, nivel: peor, quebradas: qs, umbral});
      else luego.unshift(`${qs.length} quebrada${qs.length > 1 ? 's' : ''} con laderas quemadas en nivel bajo con la lluvia prevista (la primera llega a «atención» con unos ${n(umbral)} mm en 2 horas)`);
    }
    out.sort((a, b) => (b.nivel === 'aviso') - (a.nivel === 'aviso') || (b.max || 0) - (a.max || 0));
    return {out, luego};
  }

  function item(r) {
    const nv = r.nivel === 'aviso' ? 'Aviso de impacto' : 'Atención';
    let prob = '';
    if (r.quebradas) prob = `Indicador de quebradas: ${y(r.quebradas.filter(q => q.nivel === r.nivel).map(q => esc(q.nombre)))} en «${r.nivel === 'aviso' ? 'aviso' : 'atención'}» con la lluvia prevista.`;
    else if (r.max != null && r.dias.length) prob = `${esc(r.caso.nombre)} (${esc(r.caso.regla)}): hasta ${n(r.max)} % de los 50 escenarios.`;
    if (r.gfs) prob += ` ${r.fuerte ? 'Ambiente de tormentas, algunas fuertes,' : 'Ambiente de tormentas'} según GFS: ${r.gfs}.`;
    const dias = (r.dias || []).map(x => `<span class="${x.nv}">${dia(x.f)} · ${n(x.p)} %</span>`).join('');
    return `<li class="${r.nivel}"><div><span class="av-nivel ${r.nivel}">${nv}</span><span class="tt">${esc(r.titulo)}</span></div>
      ${dias ? `<div class="av-dias">${dias}</div>` : ''}<p class="pr">${prob}</p>
      <p><span class="k">Qué puede pasar</span>${esc(r.impacto)}</p><p><span class="k">Qué se puede hacer</span>${esc(r.accion)}</p></li>`;
  }

  function pintar(id) {
    const c = E && E.comunas[id]; if (!c) return;
    sel = id; history.replaceState(null, '', '#c=' + id); $('av-q').value = c.n;
    const {out, luego} = riesgos(id);
    const global = out.some(r => r.nivel === 'aviso') ? 'aviso' : out.length ? 'atencion' : '';
    const ahora = new Date(), hasta = new Date(ahora.getTime() + 72 * 36e5);
    const fh = x => `${DIA[x.getDay()]} ${x.getDate()} ${MES[x.getMonth()]}, ${String(x.getHours()).padStart(2, '0')}:${String(x.getMinutes()).padStart(2, '0')}`;
    const titulo = global === 'aviso' ? 'Aviso de impacto' : global ? 'Atención' : 'Sin aviso';
    const frase = !out.length ? `No vemos riesgos que pasen los umbrales en ${esc(c.n)} en las próximas 72 horas.`
      : `${esc(c.n)}: ${y(out.map(r => r.titulo.toLowerCase()))} en las próximas 72 horas.`;
    const ofi = window.avisosDMC && window.avisosDMC.lista ? window.avisosDMC.lista(id) : null;
    const ofiTxt = ofi && ofi.length ? `La Dirección Meteorológica de Chile tiene ${ofi.length === 1 ? 'vigente' : 'vigentes'}: ${y(ofi.map(a => `${a.tipo} de ${a.fenomeno}`))}.` : '';
    $('boletin').className = 'boletin ' + global;
    $('boletin').innerHTML = `<div class="marca-ej">Ejemplo de producto · no es una alerta oficial</div>
      <h2><span class="av-nivel ${global}">${titulo}</span>${esc(c.n)}</h2>
      <p class="meta">${esc(c.r)} · emitido el ${fh(ahora)} · cubre hasta el ${fh(hasta)} · escenarios de la corrida ${esc(E.corrida.replace('T', ' ').replace(':00Z', ' UTC'))}</p>
      <p class="av-frase">${frase}${ofiTxt ? ' ' + esc(ofiTxt) : ''}</p>
      ${out.length ? `<ul class="av-items">${out.map(item).join('')}</ul>` : ''}
      ${luego.length ? `<p class="av-luego"><strong>A vigilar más adelante:</strong> ${y(luego.map(esc))}.</p>` : ''}`;
    // mensaje corto (WhatsApp o SMS)
    const lin = out.map(r => `• ${r.nivel === 'aviso' ? 'AVISO' : 'Atención'}: ${r.titulo.toLowerCase()}` +
      (r.dias && r.dias.length && r.max != null ? ` (${y(r.dias.filter(x => x.nv).map(x => dia(x.f)))}, ${n(r.max)} % de los escenarios)`
       : r.gfsDias ? ` (${y(r.gfsDias)}, ambiente según GFS)` : r.quebradas ? ' (indicador de quebradas)' : ''));
    $('av-texto').textContent = `Earth-2 Chile · ${c.n} · ${fh(ahora)}\n` + (out.length ? `${titulo} próximas 72 h:\n${lin.join('\n')}` : 'Sin aviso en las próximas 72 h.') +
      (ofiTxt ? `\nOficial: ${ofiTxt}` : '') + `\nDetalle: ${location.origin}${location.pathname}#c=${id}\nApoyo a la decisión; las alertas oficiales son de la DMC y SENAPRED.`;
    // confianza local
    const p = P && P.comunas[id], e = p && p.est;
    $('av-confianza').innerHTML = e && e.g != null
      ? `En ${esc(c.n)}, el pronóstico de temperatura para el día siguiente se equivocó en promedio <strong>${n(e.g, 1)} °C</strong> en 2026${e.c != null ? ` y <strong>${n(e.c, 1)} °C</strong> con el ajuste chileno` : ''}, medido en ${esc(e.nombre)} (a ${n(e.km)} km).`
      : `No hay un aeródromo en el mismo cuadrado de 25 km que permita medir el error del pronóstico en ${esc(c.n)}: el aviso va sin ajuste local.`;
    if (window.avisosDMC) window.avisosDMC.comuna(id, c.n);
  }

  function elegir(txt) {
    const t = txt.trim().toLowerCase(); const id = NOMBRES[t] || Object.keys(NOMBRES).filter(k => k.startsWith(t)).map(k => NOMBRES[k])[0];
    if (id) pintar(id);
  }
  $('av-q').addEventListener('change', e => elegir(e.target.value));
  $('av-q').addEventListener('keydown', e => { if (e.key === 'Enter') elegir(e.target.value); });
  document.querySelectorAll('.av-sug button').forEach(b => b.addEventListener('click', () => pintar(b.dataset.id)));
  $('av-copiar').addEventListener('click', () => { navigator.clipboard && navigator.clipboard.writeText($('av-texto').textContent).then(() => { $('av-copiar').textContent = 'Copiado'; setTimeout(() => $('av-copiar').textContent = 'Copiar el mensaje', 2000); }); });
  document.addEventListener('avisos-dmc', () => sel && pintar(sel));
  Promise.all([j('datos/escenarios_15d.json'), j('datos/pronostico_48h.json'), j('quebradas/indicador.json')]).then(([e, p, q]) => {
    E = e; P = p; Q = q;
    if (!E) { $('boletin').innerHTML = '<p>Los escenarios no están disponibles en este momento.</p>'; return; }
    const dl = $('av-lista');
    Object.entries(E.comunas).sort((a, b) => a[1].n.localeCompare(b[1].n, 'es')).forEach(([id, c]) => {
      NOMBRES[c.n.toLowerCase()] = id; const o = document.createElement('option'); o.value = c.n; o.label = c.r; dl.appendChild(o); });
    const h = (location.hash.match(/c=(Q\d+)/) || [])[1];
    pintar(h && E.comunas[h] ? h : A.inicial);
  });
})();
</script>"""


def pagina(head, escribir, ahora):
    import os
    aqui = os.path.dirname(os.path.abspath(__file__))
    try:
        cu = json.load(open(os.path.join(aqui, "..", "site", "quebradas", "cuencas.geojson"), encoding="utf-8"))
        qcomunas = {f["properties"]["id"]: f["properties"].get("comuna", "") for f in cu["features"]}
    except Exception:
        qcomunas = {}
    datos = json.dumps({"aviso": AVISO, "atencion": ATENCION, "inicial": INICIAL, "familias": FAMILIAS, "tormenta": TORMENTA,
                        "quebradas": QUEBRADAS, "qcomunas": qcomunas}, ensure_ascii=False)
    sugeridas = [("Q188002", "Santiago"), ("Q14484", "Las Condes"), ("Q51100", "Peñalolén"), ("Q23660303", "Antofagasta"),
                 ("Q23660191", "Valparaíso"), ("Q23660214", "Coquimbo"), ("Q31947291", "Talca"), ("Q23660141", "Temuco"),
                 ("Q23660601", "Puerto Montt")]
    html = f"""{head("Aviso · Earth-2 Chile", "Cómo se vería el aviso de impacto para un municipio: qué puede pasar en las próximas 72 horas en tu comuna, con qué probabilidad, qué hacer y el mensaje corto listo para enviar. Ejemplo de producto; no es una alerta oficial.")}
<body>
<style>{CSS}</style>
{nav("aviso")}
<div class="wrap">
<header>
  <div class="eyebrow">Aviso para municipios · ejemplo</div>
  <h1>Así le llegaría el aviso a un municipio</h1>
  <p class="lead">Lo que puede pasar en la comuna en las próximas 72 horas, con qué probabilidad, qué puede provocar y qué se puede hacer, más el mensaje corto para el teléfono del equipo de emergencias. Se arma solo, con los mismos datos que el resto del sitio. Es un ejemplo de producto: las alertas oficiales son de la Dirección Meteorológica de Chile y de SENAPRED, y van siempre primero.</p>
  <div class="av-buscar"><label for="av-q" class="eyebrow">Comuna</label><input id="av-q" list="av-lista" autocomplete="off" placeholder="Escribe tu comuna"><datalist id="av-lista"></datalist></div>
  <div class="av-sug">{''.join(f'<button type="button" data-id="{i}">{nombre}</button>' for i, nombre in sugeridas)}</div>
</header>
{aviso_oficial.html(modo="comuna")}
<section class="card"><div class="boletin" id="boletin" aria-live="polite"><p>Cargando el aviso…</p></div></section>
<section class="card av-corto">
  <div class="sec-head"><h2>El mensaje corto</h2><p class="muted">Lo que llegaría por WhatsApp, SMS o correo al equipo de emergencias, con el enlace al detalle.</p></div>
  <pre id="av-texto"></pre><button type="button" id="av-copiar">Copiar el mensaje</button>
</section>
<section class="card">
  <div class="sec-head"><h2>¿Cuánto confiar?</h2></div>
  <p id="av-confianza"></p>
  <p>Los dos avisos de tormenta se probaron hacia atrás con sus umbrales publicados: <a href="eventos.html#tormentas">qué marcaron y qué no</a>. El error de cada modelo en cada aeródromo y estación se publica todos los días en <a href="zona.html">Tu zona</a>.</p>
  <details><summary>Cómo se decide el nivel</summary><div class="body">
    <p>Para cada riesgo se cuenta en cuántos de los 50 escenarios del {d("ensamble", definicion="Cincuenta versiones del pronóstico de la IA de ECMWF (AIFS-ENS), cada una con un punto de partida un poco distinto: si el caso aparece en muchas, es más probable.")} de la IA de ECMWF aparece cada día. <strong>Aviso de impacto</strong>: en {AVISO} % o más algún día de las próximas 72 horas. <strong>Atención</strong>: desde {ATENCION} %. De cada familia (frío, calor, lluvia, viento, nieve, incendio) se muestra el caso más severo que llega a atención; las reglas de cada caso están en <a href="escenarios.html">Escenarios</a>.</p>
    <p>Las tormentas se marcan a lo más con <strong>atención</strong>: los modelos ven el ambiente a 25 km, no el lugar exacto; si se forma una, el satélite la sigue en <a href="envivo.html">En vivo</a>. En Santiago oriente, las quebradas con laderas quemadas usan el nivel de su <a href="quebradas.html">indicador</a>.</p>
    <p>Son reglas de producto, a la vista. Con cada municipio se ajustan a lo que necesita decidir y a su costo de una falsa alarma, siempre midiendo las falsas alarmas en días comunes y nunca ajustándolas a un evento raro.</p>
  </div></details>
</section>
{aviso()}
{pie(ahora)}
</div>
<script>window.AVISO = {datos};</script>
{JS}
{JS_DEF}
</body>
</html>
"""
    return escribir("aviso.html", html)

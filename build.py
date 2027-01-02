#!/usr/bin/env python3
"""Generador estático de sgracia.es — solo biblioteca estándar (diseño cartel)."""
import hashlib
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "_site"
DOMINIO = "https://sgracia.es"
OG_IMG = "/img/og.png"
DESCRIPCION_SITIO = "Sistemas de IA en producción y lo que se rompe por el camino."
RUTA_ACTUAL = ["index"]
CSS_V = hashlib.sha1((Path(__file__).parent / "style.css").read_bytes()).hexdigest()[:8]

MESES = {"01": "ene", "02": "feb", "03": "mar", "04": "abr", "05": "may", "06": "jun",
         "07": "jul", "08": "ago", "09": "sep", "10": "oct", "11": "nov", "12": "dic"}

COSAS = []

# Contador de vistas propio. Vacío = no se inyecta nada y el sitio se compila igual que antes.
# Se rellena con la URL del Worker cuando esté desplegado (ver /opt/data/web/contador/README.md).
CONTADOR_URL = "https://sgracia-contador.sergio-gracia-martinez.workers.dev"

CONTADOR_JS = """<script>
/* contador propio: un aviso y nada mas. sin cookies, sin ip, sin referrer. */
(function () {
  if (location.hostname !== "sgracia.es") return;
  try {
    fetch("__CONTADOR__", {
      method: "POST",
      mode: "no-cors",
      keepalive: true,
      credentials: "omit",
      referrerPolicy: "no-referrer",
      body: JSON.stringify({ p: location.pathname })
    });
  } catch (e) {}
})();
</script>"""



def fecha_corta(iso: str) -> str:
    a, m, d = iso.split("-")
    return f"{int(d)} {MESES[m]} {a}"


def inline(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" loading="lazy">', t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def _tabla(bloque: str) -> str:
    lineas = [l.strip() for l in bloque.strip().splitlines() if l.strip()]
    cab = [c.strip() for c in lineas[0].strip("|").split("|")]
    filas = []
    for l in lineas[2:]:
        celdas = [c.strip() for c in l.strip("|").split("|")]
        filas.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in celdas) + "</tr>")
    thead = "<tr>" + "".join(f"<th>{inline(c)}</th>" for c in cab) + "</tr>"
    return f'<table class="tabla"><thead>{thead}</thead><tbody>{"".join(filas)}</tbody></table>'


def _ficha(bloque: str) -> str:
    celdas = []
    for linea in bloque.strip().splitlines()[1:]:
        if linea.strip().startswith(":::") or ":" not in linea:
            continue
        k, v = linea.split(":", 1)
        if not k.strip() or not v.strip():
            continue
        celdas.append(f"<div><dt>{inline(k.strip())}</dt><dd>{inline(v.strip())}</dd></div>")
    return f'<dl class="ficha">{"".join(celdas)}</dl>'


def md_a_html(texto: str) -> str:
    salida, en_lista = [], False
    for bloque in re.split(r"\n{2,}", texto.strip()):
        b = bloque.strip()
        if not b:
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)$", b)
        if b.startswith(":::") and b.splitlines()[0].strip().startswith("::: ficha"):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(_ficha(b))
        elif b.startswith("|") and len(b.splitlines()) > 1 and re.match(r"^\|[\s:\-|]+\|$", b.splitlines()[1].strip()):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(_tabla(b))
        elif m_img:
            if en_lista:
                salida.append("</ul>"); en_lista = False
            alt, src, mod = m_img.group(1), m_img.group(2), (m_img.group(3) or "")
            clase = f' class="{mod}"' if mod else ""
            pie = f"<figcaption>{inline(alt)}</figcaption>" if alt else ""
            salida.append(f'<figure><img{clase} src="{html.escape(src)}" alt="{html.escape(alt)}" loading="lazy">{pie}</figure>')
        elif b.startswith("!video"):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            m = re.match(r"!video\(([^)\s]+)\)\s*(.*)", b, re.S)
            if m:
                txt = m.group(2).strip()
                pie = f"<figcaption>{inline(txt)}</figcaption>" if txt else ""
                salida.append('<figure class="cine"><video src="' + html.escape(m.group(1)) +
                              '" autoplay loop muted playsinline preload="metadata"></video>' + pie + '</figure>')
        elif b.startswith("## "):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(f"<h2>{inline(b[3:])}</h2>")
        elif b.startswith("> "):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(f"<blockquote>{inline(b[2:])}</blockquote>")
        elif b.startswith("- "):
            if not en_lista:
                salida.append("<ul>"); en_lista = True
            for linea in b.split("\n"):
                if linea.strip().startswith("- "):
                    salida.append(f"<li>{inline(linea.strip()[2:])}</li>")
        else:
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(f"<p>{inline(b)}</p>")
    if en_lista:
        salida.append("</ul>")
    return "\n".join(salida)


def leer_posts():
    posts = []
    carpeta = RAIZ / "content" / "posts"
    if not carpeta.exists():
        return []
    for fichero in sorted(carpeta.glob("*.md")):
        crudo = fichero.read_text(encoding="utf-8")
        meta, _, cuerpo = crudo.partition("\n---\n")
        datos = {}
        for linea in meta.splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k.strip()] = v.strip().strip('"')
        posts.append({"slug": fichero.stem, "titulo": datos.get("titulo", fichero.stem),
                      "fecha": datos.get("fecha", "2026-01-01"), "resumen": datos.get("resumen", ""),
                      "cuerpo": cuerpo.strip()})
    return sorted(posts, key=lambda p: p["fecha"], reverse=True)


def fila(p, numero, ultima=False):
    return f"""      <div class="fila">
        <div class="f"><span class="num">{numero:02d}</span>{fecha_corta(p['fecha'])}</div>
        <div><h3><a href="/blog/{p['slug']}.html">{html.escape(p['titulo'])}</a></h3>
          <p>{html.escape(p['resumen'])}</p>
          <p class="leer"><a href="/blog/{p['slug']}.html">Leer entrada</a></p></div>
      </div>"""


def cosa(nombre, desc, vivo):
    estado = '<span class="v">en vivo</span>' if vivo else "uso propio"
    return f'<p><b>{html.escape(nombre)}</b> — {html.escape(desc)} {estado}</p>'


def bloque_cosas() -> str:
    cosas = leer_cosas()
    if not cosas:
        return '      <p class="cap">Sin cosas todavía</p>'
    filas = "\n".join(
        f'<p><a href="/cosas/{c["slug"]}/">{html.escape(c["titulo"])}</a> <span class="est">{html.escape(c["estado"])}</span></p>'
        for c in cosas)
    return f'      <p class="cap">Cosas</p>\n      <div class="cosas">\n{filas}\n      </div>' 


def nav() -> str:
    partes = []
    if RUTA_ACTUAL[0] != "index":
        partes.append('<a href="/">Inicio</a>')
    partes += ['<a href="/blog/">Blog</a>', '<a href="/cosas/">Cosas</a>', '<a href="/sobre/">Sobre</a>']
    return "".join(partes)


def contador() -> str:
    """El aviso al contador, o nada si aún no hay Worker al que llamar."""
    if not CONTADOR_URL:
        return ""
    return CONTADOR_JS.replace('"__CONTADOR__"', repr(CONTADOR_URL + "/h"))


def metas(titulo: str, descripcion: str, url: str = "/", tipo: str = "website", jsonld=None) -> str:
    """Etiquetas de previsualización al compartir. HTML plano: ni cookies ni scripts de terceros."""
    desc = descripcion or DESCRIPCION_SITIO
    limpio = titulo.split(" · ")[0]
    absoluta = DOMINIO + url
    imagen = DOMINIO + OG_IMG
    lineas = [
        f'<link rel="canonical" href="{absoluta}">',
        f'<meta property="og:type" content="{tipo}">',
        '<meta property="og:site_name" content="sgracia.es">',
        '<meta property="og:locale" content="es_ES">',
        f'<meta property="og:title" content="{html.escape(limpio)}">',
        f'<meta property="og:description" content="{html.escape(desc)}">',
        f'<meta property="og:url" content="{absoluta}">',
        f'<meta property="og:image" content="{imagen}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Sergio Gracia · software y sistemas de IA en producción">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html.escape(limpio)}">',
        f'<meta name="twitter:description" content="{html.escape(desc)}">',
        f'<meta name="twitter:image" content="{imagen}">',
    ]
    if jsonld:
        lineas.append('<script type="application/ld+json">'
                      + json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")) + '</script>')
    return "\n".join(lineas)


def pagina(titulo: str, cuerpo: str, descripcion: str = "", raiz: str = "", pie_cosas: bool = True,
           url: str = "/", tipo: str = "website", jsonld=None) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descripcion or DESCRIPCION_SITIO)}">
{metas(titulo, descripcion, url, tipo, jsonld)}
<link rel="stylesheet" href="{raiz}style.css?v={CSS_V}">
<link rel="icon" href="{raiz}favicon.svg" type="image/svg+xml">
<link rel="icon" sizes="32x32" href="{raiz}img/favicon-32.png">
<link rel="apple-touch-icon" href="{raiz}img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="sgracia.es" href="{raiz}feed.xml">
</head>
<body>
<div class="marcas" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div class="lienzo">
  <div class="registro"></div>
  <a class="marca" href="/" aria-label="Inicio"><span>Sergio</span><span class="g">Gracia</span></a>
  <div class="filete"></div>
  <div class="bajo">
    <span>Software · sistemas de IA en producción</span>
    <span>Barcelona</span>
    <nav>{nav()}</nav>
  </div>
{cuerpo}
  <div class="pie">
    <div>
{bloque_cosas() if pie_cosas else ''}
    </div>
    <div class="fin">
      sergio@sgracia.es<br>
      <a href="https://github.com/SergioGracia">GitHub</a> · <a href="https://linkedin.com/in/sgracia">LinkedIn</a> · <a href="{raiz}feed.xml">RSS</a><br>
      Sin cookies, sin rastreadores, sin datos tuyos
    </div>
  </div>
</div>
{contador()}
</body>
</html>
"""


def leer_ahora():
    fichero = RAIZ / "content" / "ahora.md"
    return fichero.read_text(encoding="utf-8").strip() if fichero.exists() else ""


def cuerpo_portada(posts) -> str:
    """Destacado + lista densa + las cosas en la barra lateral.

    Antes las cosas caían al final, a pantalla y media de scroll, y no las veía nadie.
    """
    if not posts:
        return ('  <div class="cuerpo portada">\n    <p>Todavía no hay nada escrito. '
                'La estructura está montada; el primer texto llegará cuando esté.</p>\n  </div>')

    ultima = posts[0]
    filas = "\n".join(
        '        <li><span class="f">%s</span><a href="/blog/%s.html">%s</a></li>'
        % (fecha_corta(p["fecha"]), p["slug"], html.escape(p["titulo"]))
        for p in posts[1:8])

    cosas = leer_cosas()
    sistemas = [c for c in cosas if c["tipo"] == "sistema"]
    otros = sorted([c for c in cosas if c["tipo"] != "sistema"], key=lambda c: c["fecha"], reverse=True)
    minis = ""
    for c in (sistemas + otros)[:3]:
        tipo, _ = etiqueta_tipo(c["tipo"], cosas)
        minis += ('\n        <article class="mini"><h3><a href="/cosas/%s/">%s</a></h3>'
                  '<p>%s</p><span class="estado">%s · %s</span></article>'
                  % (c["slug"], html.escape(c["titulo"]), html.escape(c["resumen"]),
                     html.escape(tipo), html.escape(c["estado"])))

    ahora = leer_ahora()
    lado = ""
    if ahora:
        lado = '\n          <p class="cap">Ahora</p>\n          <div class="ahora">%s</div>' % md_a_html(ahora)

    return f"""  <div class="cuerpo portada">
    <section class="destacado">
      <p class="cap">Lo último</p>
      <div class="hero">
        <div>
          <h2><a href="/blog/{ultima['slug']}.html">{html.escape(ultima['titulo'])}</a></h2>
          <p class="ent">{html.escape(ultima['resumen'])}</p>
          <p class="meta">{fecha_corta(ultima['fecha'])} · <a href="/blog/{ultima['slug']}.html">seguir leyendo</a></p>
        </div>
        <div class="lado">{lado}
          <p class="cap">Quién escribe</p>
          <p class="quien">Veinte años escribiendo software; los últimos, sistemas de IA en producción.</p>
        </div>
      </div>
    </section>
    <div class="dos">
      <div>
        <h2 class="tit-sec">Últimas entradas <a class="mas" href="/blog/">todas &rarr;</a></h2>
        <ol class="lista-densa">
{filas}
        </ol>
      </div>
      <aside class="rail">
        <h2 class="tit-sec">Cosas <a class="mas" href="/cosas/">todas &rarr;</a></h2>{minis}
      </aside>
    </div>
  </div>"""


def cuerpo_blog(posts) -> str:
    total = len(posts)
    filas = "\n".join(fila(p, total - i) for i, p in enumerate(posts))
    if not filas:
        filas = """      <div class="fila"><div class="f"><span class="num">—</span>&nbsp;</div>
        <div><h3>Sin entradas</h3><p>Aquí aparecerán, de la más nueva a la más vieja.</p></div></div>"""
    return f"""  <div class="cuerpo">
    <div class="izq">
      <p class="cap">Blog</p>
      <p>Todo lo publicado, de lo más nuevo a lo más viejo. Sin periodicidad y sin promesas de cadencia.</p>
      <p><a href="/">Volver a la portada</a></p>
    </div>
    <div class="der">
{filas}
    </div>
  </div>"""


def nav_entradas(anterior, siguiente) -> str:
    if not anterior and not siguiente:
        return ""
    izq = ''
    der = ''
    if anterior:
        izq = f'<a href="/blog/{anterior["slug"]}.html"><span class="et">Anterior</span><span class="ti">{html.escape(anterior["titulo"])}</span></a>'
    if siguiente:
        der = f'<a class="sig" href="/blog/{siguiente["slug"]}.html"><span class="et">Siguiente</span><span class="ti">{html.escape(siguiente["titulo"])}</span></a>'
    return f'  <nav class="nav-entradas">{izq}{der}</nav>\n'


PROGRESO_JS = """<script>
(function () {
  var barra = document.getElementById("progreso");
  if (!barra) return;
  function medir() {
    var d = document.documentElement;
    var max = d.scrollHeight - d.clientHeight;
    var p = max > 0 ? (window.scrollY || d.scrollTop) / max : 0;
    barra.style.width = (Math.min(1, Math.max(0, p)) * 100) + "%";
  }
  addEventListener("scroll", medir, { passive: true });
  addEventListener("resize", medir);
  medir();
})();
</script>"""


def cuerpo_entrada(p, anterior=None, siguiente=None) -> str:
    cuerpo = f"""  <div id="progreso" aria-hidden="true"></div>
  <div class="lectura">
    <p class="fecha-suelta">{fecha_corta(p['fecha'])}</p>
    <h1>{html.escape(p['titulo'])}</h1>
    <p class="entradilla">{html.escape(p['resumen'])}</p>
{md_a_html(p['cuerpo'])}
    {nav_entradas(anterior, siguiente)}
  </div>
"""
    return cuerpo + PROGRESO_JS + "\n"


def leer_cosas():
    cosas = []
    carpeta = RAIZ / "content" / "cosas"
    if not carpeta.exists():
        return []
    for fichero in sorted(carpeta.glob("*.md")):
        crudo = fichero.read_text(encoding="utf-8")
        meta, _, cuerpo = crudo.partition("\n---\n")
        datos = {}
        for linea in meta.splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k.strip()] = v.strip().strip('"')
        cosas.append({
            "slug": fichero.stem,
            "titulo": datos.get("titulo", fichero.stem),
            "tipo": datos.get("tipo", "juguete"),
            "estado": datos.get("estado", "en curso"),
            "fecha": datos.get("fecha", "2026-01-01"),
            "resumen": datos.get("resumen", ""),
            "orden": int(datos.get("orden", "100")),
            "seccion": datos.get("seccion", ""),
            "cuerpo": cuerpo.strip(),
        })
    return sorted(cosas, key=lambda c: (c["tipo"] != "sistema", c["orden"], c["fecha"]), reverse=False)


TIPOS = {
    "sistema": ("Sistemas",
                "Los gordos. Varias piezas, estado que persiste y la capacidad de romperse a las tres de la mañana."),
    "juguete": ("Juguetes y chorradas",
                "Un rato bien empleado en algo que no le sirve a nadie."),
}


def etiqueta_tipo(tipo: str, cosas) -> tuple:
    """Un tipo nuevo no necesita tocar el código: sale con el rótulo que traiga su fichero."""
    if tipo in TIPOS:
        return TIPOS[tipo]
    for c in cosas:
        if c.get("seccion"):
            return (c["seccion"], "")
    return (tipo.replace("-", " ").capitalize(), "")


def ancla(tipo: str) -> str:
    return tipo if tipo.endswith("s") else tipo + "s"


def fila_sistema(c) -> str:
    return f"""      <div class="fila">
        <div class="f"><span class="est">{html.escape(c['estado'])}</span></div>
        <div><h3><a href="/cosas/{c['slug']}/">{html.escape(c['titulo'])}</a></h3>
          <p>{html.escape(c['resumen'])}</p></div>
      </div>"""


def fila_juguete(c) -> str:
    return f"""      <div class="fila juguete">
        <div class="f">{fecha_corta(c['fecha'])}</div>
        <div><h3><a href="/cosas/{c['slug']}/">{html.escape(c['titulo'])}</a></h3>
          <p>{html.escape(c['resumen'])}</p></div>
      </div>"""


def cuerpo_cosas(cosas) -> str:
    if not cosas:
        return """  <div class="cuerpo">
    <div class="izq">
      <p class="cap">Cosas</p>
      <p>Aquí irán las herramientas propias, cada una con su estado real: en vivo, uso propio o en curso.</p>
      <p>De momento está vacío. Se llenará cuando haya algo que merezca estar.</p>
      <p><a href="/">Volver a la portada</a></p>
    </div>
    <div class="der">
      <div class="fila"><div class="f"><span class="num">—</span>&nbsp;</div>
        <div><h3>Nada publicado aún</h3><p>Un escaparate sin estado es una lista de deseos. Cuando haya algo, aparecerá aquí con su fecha.</p></div></div>
    </div>
  </div>"""
    grupos = {}
    for c in cosas:
        grupos.setdefault(c["tipo"], []).append(c)
    orden = sorted(grupos, key=lambda t: (t != "sistema", t))

    indice = ""
    if len(orden) > 1:
        enlaces = " · ".join(
            f'<a href="#{ancla(t)}">{html.escape(etiqueta_tipo(t, grupos[t])[0])} ({len(grupos[t])})</a>'
            for t in orden)
        indice = f'      <p class="indice">{enlaces}</p>\n'

    bloques = []
    for tipo in orden:
        titulo, nota = etiqueta_tipo(tipo, grupos[tipo])
        pintor = fila_sistema if tipo == "sistema" else fila_juguete
        filas = "\n".join(pintor(c) for c in grupos[tipo])
        cuerpo_nota = f'\n        <p class="nota">{nota}</p>' if nota else ""
        bloques.append(f"""      <section class="bloque" id="{ancla(tipo)}">
        <h2>{html.escape(titulo)} <span class="cuenta">{len(grupos[tipo])}</span></h2>{cuerpo_nota}
        <div class="filas">
{filas}
        </div>
      </section>""")
    filas = "\n".join(bloques)
    return f"""  <div class="cuerpo">
    <div class="izq">
      <p class="cap">Cosas</p>
      <p>Lo que he construido y sigue en pie, con su estado real. Si algo está roto, se queda aquí con la fecha del último intento.</p>
      <p><a href="/">Volver a la portada</a></p>
    </div>
    <div class="der">
{indice}{filas}
    </div>
  </div>"""


def cuerpo_cosa(c) -> str:
    return f"""  <div class="lectura">
    <p class="fecha-suelta">{'Sistema' if c['tipo'] == 'sistema' else 'Juguete'} · {html.escape(c['estado'])}</p>
    <h1>{html.escape(c['titulo'])}</h1>
    <p class="entradilla">{html.escape(c['resumen'])}</p>
{md_a_html(c['cuerpo'])}
    <nav class="nav-entradas"><a href="/cosas/"><span class="et">Volver</span><span class="ti">Todas las cosas</span></a></nav>
  </div>"""


def parrafo_contador() -> str:
    """La promesa se cambia por el hecho cuando el contador existe. Así no hay forma de publicar una mentira."""
    if not CONTADOR_URL:
        return ('    <p>Si algún día quiero saber cuánta gente entra, monto un contador propio y lo digo en esta '
                'misma página.</p>\n')
    return ('    <p>La cuarta me la puse en enero de 2027 y es la que había prometido aquí: hay contador propio. '
            'Suma páginas vistas y se para ahí. No guarda tu IP, ni el navegador, ni de dónde vienes, ni pone '
            'cookies, y no se ve en ninguna parte. Es solo para saber si esto lo lee alguien.</p>\n')


def cuerpo_sobre() -> str:
    return f"""  <div class="lectura">
    <h1>Sobre este sitio</h1>
    <p class="entradilla">Llevo veinte años escribiendo software. Los últimos, montando sistemas de IA que corren en producción y contando lo que casi nadie cuenta: el coste, el fallo y el arreglo.</p>
    <p>Escribo aquí porque en LinkedIn no cabe. Las cosas que me interesan necesitan cifras, contexto y alguna vuelta atrás, y todo eso se queda fuera de mil trescientos caracteres.</p>
    <p>No soy divulgador ni tengo un método que vender. Trabajo en esto, lo mido y apunto lo que sale mal, que suele ser lo más útil. Cuando algo de lo que cuento está mal, lo corrijo al final del texto con su fecha: no reescribo en silencio, porque entonces esto dejaría de ser un cuaderno y pasaría a ser un folleto.</p>
    <p>Las reglas del sitio son tres y no las negocio. Sin cookies. Sin rastreadores. Sin pedirle el correo a nadie.</p>
{parrafo_contador()}    <p>Para escribirme: <a href="mailto:sergio@sgracia.es">sergio@sgracia.es</a>. Leo todo y contesto casi todo.</p>
  </div>"""


def feed(posts) -> str:
    items = "\n".join(f"""  <item>
    <title>{html.escape(p['titulo'])}</title>
    <link>{DOMINIO}/blog/{p['slug']}.html</link>
    <guid>{DOMINIO}/blog/{p['slug']}.html</guid>
    <pubDate>{datetime.fromisoformat(p['fecha']).strftime('%a, %d %b %Y 00:00:00 +0100')}</pubDate>
    <description>{html.escape(p['resumen'])}</description>
  </item>""" for p in posts)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>sgracia.es</title>
  <link>{DOMINIO}</link>
  <description>Sistemas de IA en producción y lo que se rompe por el camino.</description>
  <language>es</language>
{items}
</channel></rss>
"""


def ld_sitio() -> dict:
    return {"@context": "https://schema.org", "@type": "WebSite", "name": "sgracia.es",
            "url": DOMINIO + "/", "inLanguage": "es", "description": DESCRIPCION_SITIO,
            "author": {"@type": "Person", "name": "Sergio Gracia"}}


def ld_entrada(p) -> dict:
    return {"@context": "https://schema.org", "@type": "BlogPosting",
            "headline": p["titulo"], "datePublished": p["fecha"], "dateModified": p["fecha"],
            "description": p["resumen"], "inLanguage": "es",
            "mainEntityOfPage": f"{DOMINIO}/blog/{p['slug']}.html",
            "image": DOMINIO + OG_IMG,
            "author": {"@type": "Person", "name": "Sergio Gracia", "url": DOMINIO},
            "publisher": {"@type": "Person", "name": "Sergio Gracia"}}


def sitemap(posts, cosas) -> str:
    filas = [(f"{DOMINIO}/", None),
             (f"{DOMINIO}/blog/", posts[0]["fecha"] if posts else None),
             (f"{DOMINIO}/cosas/", None),
             (f"{DOMINIO}/sobre/", None)]
    filas += [(f"{DOMINIO}/blog/{p['slug']}.html", p["fecha"]) for p in posts]
    filas += [(f"{DOMINIO}/cosas/{c['slug']}/", c.get("fecha")) for c in cosas]
    items = "\n".join("  <url><loc>%s</loc>%s</url>" % (u, f"<lastmod>{f}</lastmod>" if f else "")
                      for u, f in filas)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{items}\n</urlset>\n")


ROBOTS = f"""User-agent: *
Allow: /

Sitemap: {DOMINIO}/sitemap.xml
"""


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    for sub in ("blog", "cosas", "sobre"):
        (SALIDA / sub).mkdir(parents=True)

    posts = leer_posts()
    RUTA_ACTUAL[0] = "index"
    (SALIDA / "index.html").write_text(
        pagina("sgracia.es", cuerpo_portada(posts), pie_cosas=False, url="/", jsonld=ld_sitio()),
        encoding="utf-8")
    RUTA_ACTUAL[0] = "blog"
    (SALIDA / "blog" / "index.html").write_text(
        pagina("Blog · sgracia.es", cuerpo_blog(posts), raiz="../", url="/blog/"), encoding="utf-8")
    RUTA_ACTUAL[0] = "entrada"
    for i, p in enumerate(posts):
        anterior = posts[i + 1] if i + 1 < len(posts) else None
        siguiente = posts[i - 1] if i > 0 else None
        (SALIDA / "blog" / f"{p['slug']}.html").write_text(
            pagina(f"{p['titulo']} · sgracia.es", cuerpo_entrada(p, anterior, siguiente),
                   p["resumen"], raiz="../", url=f"/blog/{p['slug']}.html", tipo="article",
                   jsonld=ld_entrada(p)), encoding="utf-8")
    RUTA_ACTUAL[0] = "cosas"
    cosas = leer_cosas()
    (SALIDA / "cosas" / "index.html").write_text(
        pagina("Cosas · sgracia.es", cuerpo_cosas(cosas), raiz="../", url="/cosas/"), encoding="utf-8")
    RUTA_ACTUAL[0] = "cosa"
    for c in cosas:
        destino = SALIDA / "cosas" / c["slug"]
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "index.html").write_text(
            pagina(f"{c['titulo']} · sgracia.es", cuerpo_cosa(c), c["resumen"], raiz="../../",
                   url=f"/cosas/{c['slug']}/"), encoding="utf-8")
    RUTA_ACTUAL[0] = "sobre"
    (SALIDA / "sobre" / "index.html").write_text(
        pagina("Sobre · sgracia.es", cuerpo_sobre(), raiz="../", url="/sobre/"), encoding="utf-8")
    (SALIDA / "feed.xml").write_text(feed(posts), encoding="utf-8")
    (SALIDA / "sitemap.xml").write_text(sitemap(posts, cosas), encoding="utf-8")
    (SALIDA / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    shutil.copy(RAIZ / "style.css", SALIDA / "style.css")
    shutil.copy(RAIZ / "favicon.svg", SALIDA / "favicon.svg")
    if (RAIZ / "static").exists():
        shutil.copytree(RAIZ / "static", SALIDA, dirs_exist_ok=True)
    if (RAIZ / "img").exists():
        shutil.copytree(RAIZ / "img", SALIDA / "img", dirs_exist_ok=True)
    print(f"compilado: {len(posts)} entradas → {SALIDA}")


if __name__ == "__main__":
    main()

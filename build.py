#!/usr/bin/env python3
"""Generador estático de sgracia.es — solo biblioteca estándar (diseño cartel)."""
import hashlib
import html
import re
import shutil
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "_site"
DOMINIO = "https://sgracia.es"
RUTA_ACTUAL = ["index"]
CSS_V = hashlib.sha1((Path(__file__).parent / "style.css").read_bytes()).hexdigest()[:8]

MESES = {"01": "ene", "02": "feb", "03": "mar", "04": "abr", "05": "may", "06": "jun",
         "07": "jul", "08": "ago", "09": "sep", "10": "oct", "11": "nov", "12": "dic"}

COSAS = []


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


def md_a_html(texto: str) -> str:
    salida, en_lista = [], False
    for bloque in re.split(r"\n{2,}", texto.strip()):
        b = bloque.strip()
        if not b:
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)$", b)
        if m_img:
            if en_lista:
                salida.append("</ul>"); en_lista = False
            alt, src, mod = m_img.group(1), m_img.group(2), (m_img.group(3) or "")
            clase = f' class="{mod}"' if mod else ""
            pie = f"<figcaption>{inline(alt)}</figcaption>" if alt else ""
            salida.append(f'<figure><img{clase} src="{html.escape(src)}" alt="{html.escape(alt)}" loading="lazy">{pie}</figure>')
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


def fila(p, i, ultima=False):
    return f"""      <div class="fila">
        <div class="f"><span class="num">{i:02d}</span>{fecha_corta(p['fecha'])}</div>
        <div><h3><a href="/blog/{p['slug']}.html">{html.escape(p['titulo'])}</a></h3>
          <p>{html.escape(p['resumen'])}</p></div>
      </div>"""


def cosa(nombre, desc, vivo):
    estado = '<span class="v">en vivo</span>' if vivo else "uso propio"
    return f'<p><b>{html.escape(nombre)}</b> — {html.escape(desc)} {estado}</p>'


def bloque_cosas() -> str:
    if not COSAS:
        return '      <p class="cap">Sin cosas todavía</p>'
    filas = "\n".join(cosa(*c) for c in COSAS)
    return f'      <p class="cap">Cosas</p>\n      <div class="cosas">\n{filas}\n      </div>' 


def nav() -> str:
    partes = []
    if RUTA_ACTUAL[0] != "index":
        partes.append('<a href="/">Inicio</a>')
    partes += ['<a href="/blog/">Blog</a>', '<a href="/cosas/">Cosas</a>', '<a href="/sobre/">Sobre</a>']
    return "".join(partes)


def pagina(titulo: str, cuerpo: str, descripcion: str = "", raiz: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descripcion or 'Sistemas de IA en producción y lo que se rompe por el camino.')}">
<link rel="stylesheet" href="{raiz}style.css?v={CSS_V}">
<link rel="icon" href="{raiz}favicon.svg" type="image/svg+xml">
<link rel="icon" sizes="32x32" href="{raiz}img/favicon-32.png">
<link rel="apple-touch-icon" href="{raiz}img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="sgracia.es" href="{raiz}feed.xml">
</head>
<body>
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
{bloque_cosas()}
    </div>
    <div class="fin">
      sergio@sgracia.es<br>
      <a href="https://github.com/SergioGracia">GitHub</a> · <a href="https://linkedin.com/in/sgracia">LinkedIn</a> · <a href="{raiz}feed.xml">RSS</a><br>
      Este sitio no mide nada
    </div>
  </div>
</div>
</body>
</html>
"""


def cuerpo_portada(posts) -> str:
    filas = "\n".join(fila(p, i + 1) for i, p in enumerate(posts[:6]))
    if not filas:
        filas = """      <div class="fila">
        <div class="f"><span class="num">—</span>&nbsp;</div>
        <div><h3>Todavía no hay nada escrito</h3><p>La estructura está montada. El primer texto llegará cuando esté, no antes.</p></div>
      </div>"""
    return f"""  <div class="cuerpo">
    <div class="izq">
      <p class="cap">Quién escribe</p>
      <p>Veinte años escribiendo software. Los últimos, montando sistemas de IA que corren en producción y apuntando lo que se rompe por el camino.</p>
      <p>Aquí va lo largo: lo que no cabe en mil trescientos caracteres.</p>
      <p><a href="/blog/">Blog</a><br><a href="/cosas/">Cosas</a><br><a href="/sobre/">Sobre este sitio</a></p>
    </div>
    <div class="der">
{filas}
    </div>
  </div>"""


def cuerpo_blog(posts) -> str:
    filas = "\n".join(fila(p, i + 1) for i, p in enumerate(posts))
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


def cuerpo_entrada(p, anterior=None, siguiente=None) -> str:
    return f"""  <div class="lectura">
    <p class="fecha-suelta">{fecha_corta(p['fecha'])}</p>
    <h1>{html.escape(p['titulo'])}</h1>
    <p class="entradilla">{html.escape(p['resumen'])}</p>
{md_a_html(p['cuerpo'])}
    {nav_entradas(anterior, siguiente)}
  </div>"""


def cuerpo_cosas() -> str:
    if not COSAS:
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
    filas = "\n".join(
        f"""      <div class="fila"><div class="f"><span class="num">0{i+1}</span>{'en vivo' if vivo else 'propio'}</div>
        <div><h3>{html.escape(n)}</h3><p>{html.escape(d)}</p></div></div>"""
        for i, (n, d, vivo) in enumerate(COSAS))
    return f"""  <div class="cuerpo">
    <div class="izq">
      <p class="cap">Cosas</p>
      <p>Herramientas propias, con su estado real. Si algo está roto, se queda aquí con la fecha del último intento.</p>
      <p><a href="/">Volver a la portada</a></p>
    </div>
    <div class="der">
{filas}
    </div>
  </div>"""


def cuerpo_sobre() -> str:
    return """  <div class="lectura">
    <h1>Sobre este sitio</h1>
    <p class="entradilla">Llevo veinte años escribiendo software. Los últimos, montando sistemas de IA que corren en producción y contando lo que casi nadie cuenta: el coste, el fallo y el arreglo.</p>
    <p>Escribo aquí porque en LinkedIn no cabe. Las cosas que me interesan necesitan cifras, contexto y alguna vuelta atrás, y todo eso se queda fuera de mil trescientos caracteres.</p>
    <p>No soy divulgador ni tengo un método que vender. Trabajo en esto, lo mido y apunto lo que sale mal, que suele ser lo más útil. Cuando algo de lo que cuento está mal, lo corrijo al final del texto con su fecha: no reescribo en silencio, porque entonces esto dejaría de ser un cuaderno y pasaría a ser un folleto.</p>
    <p>Las reglas del sitio son tres y no las negocio. Sin cookies. Sin rastreadores. Sin pedirle el correo a nadie. Si algún día quiero saber cuánta gente entra, monto un contador propio y lo digo en esta misma página.</p>
    <p>Para escribirme: <a href="mailto:sergio@sgracia.es">sergio@sgracia.es</a>. Leo todo y contesto casi todo.</p>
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


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    for sub in ("blog", "cosas", "sobre"):
        (SALIDA / sub).mkdir(parents=True)

    posts = leer_posts()
    RUTA_ACTUAL[0] = "index"
    (SALIDA / "index.html").write_text(pagina("sgracia.es", cuerpo_portada(posts)), encoding="utf-8")
    RUTA_ACTUAL[0] = "blog"
    (SALIDA / "blog" / "index.html").write_text(
        pagina("Blog · sgracia.es", cuerpo_blog(posts), raiz="../"), encoding="utf-8")
    RUTA_ACTUAL[0] = "entrada"
    for i, p in enumerate(posts):
        anterior = posts[i + 1] if i + 1 < len(posts) else None
        siguiente = posts[i - 1] if i > 0 else None
        (SALIDA / "blog" / f"{p['slug']}.html").write_text(
            pagina(f"{p['titulo']} · sgracia.es", cuerpo_entrada(p, anterior, siguiente),
                   p["resumen"], raiz="../"), encoding="utf-8")
    RUTA_ACTUAL[0] = "cosas"
    (SALIDA / "cosas" / "index.html").write_text(
        pagina("Cosas · sgracia.es", cuerpo_cosas(), raiz="../"), encoding="utf-8")
    RUTA_ACTUAL[0] = "sobre"
    (SALIDA / "sobre" / "index.html").write_text(
        pagina("Sobre · sgracia.es", cuerpo_sobre(), raiz="../"), encoding="utf-8")
    (SALIDA / "feed.xml").write_text(feed(posts), encoding="utf-8")
    shutil.copy(RAIZ / "style.css", SALIDA / "style.css")
    shutil.copy(RAIZ / "favicon.svg", SALIDA / "favicon.svg")
    if (RAIZ / "img").exists():
        shutil.copytree(RAIZ / "img", SALIDA / "img", dirs_exist_ok=True)
    print(f"compilado: {len(posts)} entradas → {SALIDA}")


if __name__ == "__main__":
    main()

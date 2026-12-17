#!/usr/bin/env python3
"""Generador estático de sgracia.es — solo biblioteca estándar.

Uso:
    python3 build.py            # compila a ./_site
"""
import html
import os
import re
import shutil
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "_site"
DOMINIO = "https://sgracia.es"

MESES = {"01": "ene", "02": "feb", "03": "mar", "04": "abr", "05": "may", "06": "jun",
         "07": "jul", "08": "ago", "09": "sep", "10": "oct", "11": "nov", "12": "dic"}


def fecha_corta(iso: str) -> str:
    a, m, d = iso.split("-")
    return f"{int(d)} {MESES[m]} {a}"


def md_a_html(texto: str) -> str:
    """Markdown mínimo: párrafos, ## títulos, **negrita**, *cursiva*, > cita, - listas, enlaces y código."""
    salida = []
    en_lista = False
    for bloque in re.split(r"\n{2,}", texto.strip()):
        b = bloque.strip()
        if not b:
            continue
        if b.startswith("## "):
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
                linea = linea.strip()
                if linea.startswith("- "):
                    salida.append(f"<li>{inline(linea[2:])}</li>")
        elif b.startswith("```"):
            if en_lista:
                salida.append("</ul>"); en_lista = False
            codigo = b.strip("`").strip("\n")
            codigo = re.sub(r"^[a-z]+\n", "", codigo)
            salida.append(f"<pre><code>{html.escape(codigo)}</code></pre>")
        else:
            if en_lista:
                salida.append("</ul>"); en_lista = False
            salida.append(f"<p>{inline(b)}</p>")
    if en_lista:
        salida.append("</ul>")
    return "\n".join(salida)


def inline(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def leer_posts():
    posts = []
    for fichero in sorted((RAIZ / "content" / "posts").glob("*.md")):
        crudo = fichero.read_text(encoding="utf-8")
        meta, _, cuerpo = crudo.partition("\n---\n")
        datos = {}
        for linea in meta.splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k.strip()] = v.strip().strip('"')
        posts.append({
            "slug": fichero.stem,
            "titulo": datos.get("titulo", fichero.stem),
            "fecha": datos.get("fecha", "2026-01-01"),
            "resumen": datos.get("resumen", ""),
            "cuerpo": cuerpo.strip(),
        })
    return sorted(posts, key=lambda p: p["fecha"], reverse=True)


COSAS = [
    ("01", "Certidem", "En vivo", False,
     "Certifica que una dependencia ha muerto. Con causa, fecha y sin pésame."),
    ("02", "Atalaya", "Uso propio", True,
     "Miro el mercado laboral una vez al día para no mirarlo cinco."),
    ("03", "Cuaderno", "En vivo", False,
     "Una línea por cosa hecha. Lo único que sobrevivió a los gestores de tareas."),
    ("04", "Hueco reservado", "En curso", True,
     "Aquí irá lo siguiente. Si tarda, es que sigue roto."),
]


def pagina(titulo: str, cuerpo: str, descripcion: str = "", ruta: str = "index.html") -> str:
    raiz = "../" if "/" in ruta else ""
    desc = descripcion or "Sistemas de IA en producción y lo que se rompe por el camino."
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{raiz}style.css">
<link rel="alternate" type="application/rss+xml" title="sgracia.es" href="{raiz}feed.xml">
</head>
<body>
<div class="wrap">
{header()}
{cuerpo}
<footer>
  <span>sergio (at) sgracia.es · página 1 de 1 · tirada: 1</span>
  <span><a href="https://github.com/SergioGracia">GitHub</a> · <a href="https://linkedin.com/in/sgracia">LinkedIn</a> · <a href="{raiz}feed.xml">RSS</a></span>
</footer>
</div>
</body>
</html>
"""


def header() -> str:
    return """  <div class="masthead">
    <a class="home" href="/">sgracia.es</a>
    <div class="ed">Sergio Gracia · Barcelona · exp. 26/12 · tomo I</div>
  </div>
  <div class="submasthead">
    <span>Publicación irregular</span><span>Distribución gratuita</span><span>Sin publicidad, sin cookies, sin usted</span>
  </div>"""


def portada(posts) -> str:
    if not posts:
        return """  <div class="lede">
    <div class="left">
      <div class="kicker">Estructura lista</div>
      <h2>Aquí irá lo primero que escriba</h2>
      <p class="standfirst">El sitio está montado y vacío a propósito. Antes de publicar nada, las piezas: portada, escritos, cosas y esta página.</p>
    </div>
    <div class="right">
      <div class="k">En este sitio</div>
      <ol>
        <li>Sistemas de IA que aguantan un lunes. Con cifras, no con adjetivos.</li>
        <li>Herramientas propias con su estado real: en vivo, en curso o muerta de vergüenza.</li>
        <li>Nada que no haya roto antes en mi casa.</li>
      </ol>
    </div>
  </div>

  <div class="band"><a href="/blog/">Escritos</a><span class="n">0 entregas · sin periodicidad</span></div>

  <div class="band"><a href="/cosas/">Cosas</a><span class="n">herramientas, no escaparate</span></div>
  <div class="cosas" id="cosas-vacio"></div>

  <div class="notas">
    <div class="nota">Publicación irregular. Sin publicidad, sin cookies, sin usted.</div>
  </div>"""
    ultimo = posts[0]
    resto = posts[1:5]
    filas = "\n".join(
        f"""    <div class="post">
      <div class="date">{fecha_corta(p['fecha'])}</div>
      <h3><a href="/blog/{p['slug']}.html">{html.escape(p['titulo'])}</a></h3>
      <p>{html.escape(p['resumen'])}</p>
    </div>""" for p in resto)
    cosas = "\n".join(
        f"""    <div class="cosa"><div class="n">{n}</div><div class="name">{html.escape(nombre)}</div>
      <div class="desc">{html.escape(desc)}</div>
      <div class="st{' dim' if dim else ''}">{estado}</div></div>""" for n, nombre, estado, dim, desc in COSAS)
    return f"""  <div class="lede">
    <div class="left">
      <div class="kicker">Entrega nº {len(posts)}</div>
      <h2><a href="/blog/{ultimo['slug']}.html">{html.escape(ultimo['titulo'])}</a></h2>
      <p class="standfirst">{html.escape(ultimo['resumen'])}</p>
    </div>
    <div class="right">
      <div class="k">En este sitio</div>
      <ol>
        <li>Sistemas de IA que aguantan un lunes. Con cifras, no con adjetivos.</li>
        <li>Herramientas propias con su estado real: en vivo, en curso o muerta de vergüenza.</li>
        <li>Nada que no haya roto antes en mi casa.</li>
      </ol>
    </div>
  </div>

  <div class="band"><a href="/blog/">Escritos</a><span class="stamp">corregido a mano</span><span class="n">{len(posts)} entregas · sin periodicidad</span></div>

  <div class="posts{" una" if len(resto) < 3 else ""}">
{filas}
  </div>

  <div class="band"><a href="/cosas/">Cosas</a><span class="stamp">revisado 16.12.26</span><span class="n">herramientas, no escaparate</span></div>

  <div class="cosas">
{cosas}
  </div>

  <div class="notas">
    <div class="nota"><sup>*</sup> Nadie lee las notas al pie, pero dan aspecto de rigor.</div>
    <div class="nota">Aviso: este sitio no mide nada. Ni a usted ni a mí.</div>
    <div class="nota">Correcciones con fecha al final del texto, nunca en silencio.</div>
  </div>"""


def listado_blog(posts) -> str:
    filas = "\n".join(
        f"""    <div class="post">
      <div class="date">{fecha_corta(p['fecha'])}</div>
      <h3><a href="/blog/{p['slug']}.html">{html.escape(p['titulo'])}</a></h3>
      <p>{html.escape(p['resumen'])}</p>
    </div>""" for p in posts)
    return f"""  <div class="band"><a href="/blog/">Escritos</a><span class="n">{len(posts)} entregas · sin periodicidad</span></div>
  <div class="posts">
{filas}
  </div>"""


def entrada(p) -> str:
    return f"""  <div class="lede">
    <div class="left">
      <div class="kicker">{fecha_corta(p['fecha'])}</div>
      <h2>{html.escape(p['titulo'])}</h2>
      <p class="standfirst">{html.escape(p['resumen'])}</p>
    </div>
  </div>
  <article style="max-width:700px">
{md_a_html(p['cuerpo'])}
  </article>
  <div class="notas"><div class="nota">Si algo de esto está mal, se corrige aquí abajo con fecha. Nunca en silencio.</div></div>"""



def cosas_pagina() -> str:
    filas = "\n".join(
        f"""    <div class="cosa"><div class="n">{n}</div><div class="name">{html.escape(nombre)}</div>
      <div class="desc">{html.escape(desc)}</div>
      <div class="st{' dim' if dim else ''}">{estado}</div></div>""" for n, nombre, estado, dim, desc in COSAS)
    return f"""  <div class="band"><span>Cosas</span><span class="n">herramientas, no escaparate</span></div>
  <div class="cosas">
{filas}
  </div>
  <div class="notas">
    <div class="nota">Cada cosa lleva su estado real: en vivo, uso propio o en curso. Si algo se rompe, se queda aquí con la fecha del último intento.</div>
  </div>"""


def sobre_pagina() -> str:
    return """  <div class="lede">
    <div class="left">
      <div class="kicker">Sobre este sitio</div>
      <h2>Quién escribe y con qué reglas</h2>
      <p class="standfirst">Llevo veinte años escribiendo software. Los últimos, montando sistemas de IA que corren en producción y contando lo que casi nadie cuenta: el coste, el fallo y el arreglo.</p>
    </div>
  </div>
  <article style="max-width:700px">
<p>Escribo aquí porque en LinkedIn no cabe. Las cosas que me interesan necesitan cifras, contexto y alguna que otra vuelta atrás, y todo eso se queda fuera de mil trescientos caracteres.</p>
<p>No soy divulgador ni tengo un método que vender. Trabajo en esto, lo mido y apunto lo que sale mal, que suele ser lo más útil. Cuando algo de lo que cuento aquí está mal, lo corrijo al final del texto con su fecha: no reescribo en silencio, porque entonces esto dejaría de ser un cuaderno y pasaría a ser un folleto.</p>
<p>Las reglas del sitio son tres y no las negocio. Sin cookies. Sin rastreadores. Sin pedirle el correo a nadie. Si algún día quiero saber cuánta gente entra, monto un contador propio y lo digo en esta misma página.</p>
<p>Para escribirme: <a href="mailto:sergio@sgracia.es">sergio@sgracia.es</a>. Leo todo y contesto casi todo.</p>
  </article>"""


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
    (SALIDA / "blog").mkdir(parents=True)

    posts = leer_posts()
    (SALIDA / "index.html").write_text(pagina("sgracia.es", portada(posts)), encoding="utf-8")
    (SALIDA / "blog" / "index.html").write_text(
        pagina("Escritos · sgracia.es", listado_blog(posts), ruta="blog/index.html"), encoding="utf-8")
    (SALIDA / "cosas").mkdir(exist_ok=True)
    (SALIDA / "sobre").mkdir(exist_ok=True)

    for p in posts:
        (SALIDA / "blog" / f"{p['slug']}.html").write_text(
            pagina(f"{p['titulo']} · sgracia.es", entrada(p), descripcion=p["resumen"],
                   ruta=f"blog/{p['slug']}.html"), encoding="utf-8")
    (SALIDA / "cosas" / "index.html").write_text(
        pagina("Cosas · sgracia.es", cosas_pagina(), ruta="cosas/index.html"), encoding="utf-8")
    (SALIDA / "sobre" / "index.html").write_text(
        pagina("Sobre · sgracia.es", sobre_pagina(), ruta="sobre/index.html"), encoding="utf-8")
    (SALIDA / "feed.xml").write_text(feed(posts), encoding="utf-8")
    shutil.copy(RAIZ / "style.css", SALIDA / "style.css")
    print(f"compilado: {len(posts)} entradas → {SALIDA}")


if __name__ == "__main__":
    main()

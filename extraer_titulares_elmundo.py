#!/usr/bin/env python3
"""Extrae titulares de elmundo.es desde su feed RSS principal."""

from __future__ import annotations

import argparse
import html
import pathlib
import sys
import webbrowser
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen

RSS_URL = "https://e00-elmundo.uecdn.es/elmundo/rss/portada.xml"


def obtener_titulares(url: str, limite: int = 5) -> list[tuple[str, str]]:
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; TitularesElMundoBot/1.0)",
            "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        },
    )

    with urlopen(req, timeout=15) as resp:
        contenido = resp.read()

    raiz = ET.fromstring(contenido)
    items = raiz.findall("./channel/item")

    titulares: list[tuple[str, str]] = []
    for item in items:
        titulo = (item.findtext("title") or "").strip()
        enlace = (item.findtext("link") or "").strip()
        if titulo and enlace:
            titulares.append((titulo, enlace))
        if len(titulares) == limite:
            break

    return titulares


def guardar_html(titulares: list[tuple[str, str]], ruta_salida: pathlib.Path) -> pathlib.Path:
    filas = "\n".join(
        f'<li><a href="{html.escape(enlace)}" target="_blank" rel="noopener noreferrer">{html.escape(titulo)}</a></li>'
        for titulo, enlace in titulares
    )
    contenido_html = f"""<!doctype html>
<html lang=\"es\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>5 titulares de El Mundo</title>
</head>
<body>
  <h1>5 titulares de El Mundo</h1>
  <ul>
    {filas}
  </ul>
</body>
</html>
"""
    ruta_salida.write_text(contenido_html, encoding="utf-8")
    return ruta_salida.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extrae 5 titulares de elmundo.es y genera una página HTML con enlaces."
    )
    parser.add_argument(
        "--salida",
        type=pathlib.Path,
        default=pathlib.Path("titulares_elmundo.html"),
        help="Ruta del archivo HTML de salida (por defecto: titulares_elmundo.html)",
    )
    parser.add_argument(
        "--abrir",
        action="store_true",
        help="Abre automáticamente el archivo HTML en el navegador por defecto.",
    )
    args = parser.parse_args()

    try:
        titulares = obtener_titulares(RSS_URL, limite=5)
    except Exception as exc:
        print(f"Error al obtener titulares: {exc}", file=sys.stderr)
        return 1

    if len(titulares) < 5:
        print(
            f"Aviso: se recuperaron {len(titulares)} titulares en lugar de 5.",
            file=sys.stderr,
        )

    for i, (titulo, enlace) in enumerate(titulares, start=1):
        print(f"{i}. {titulo}\n   {enlace}")

    ruta_html = guardar_html(titulares, args.salida)
    print(f"\nPágina generada: file://{ruta_html}")

    if args.abrir:
        webbrowser.open(ruta_html.as_uri())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

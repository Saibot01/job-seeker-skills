#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Herramientas de PDF para el CV.

  pdf <archivo.html>... [--salida CARPETA]    HTML a PDF con Chrome, Edge o Chromium sin interfaz.
  texto <archivo.pdf>                          Texto del PDF, como lo leería un ATS, y cantidad de páginas.
  imagenes <archivo.pdf> [--salida CARPETA]    Una imagen PNG por página, para revisarlas a simple vista.

Si el navegador no está en un lugar estándar, indícalo con la variable CHROME_PATH.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class Alto(Exception):
    """Error que se muestra sin traza."""


def buscar_navegador() -> str:
    propio = os.environ.get("CHROME_PATH")
    if propio:
        if Path(propio).exists():
            return propio
        raise Alto(f"CHROME_PATH apunta a un archivo que no existe: {propio}")
    candidatos = []
    if sys.platform.startswith("win"):
        for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
            if base:
                candidatos += [Path(base) / "Google/Chrome/Application/chrome.exe",
                               Path(base) / "Microsoft/Edge/Application/msedge.exe",
                               Path(base) / "Chromium/Application/chrome.exe"]
    elif sys.platform == "darwin":
        candidatos += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                       Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
                       Path("/Applications/Chromium.app/Contents/MacOS/Chromium")]
    for c in candidatos:
        if c.exists():
            return str(c)
    for nombre in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    raise Alto("No encontré Chrome, Edge ni Chromium. Instala uno o indica la ruta con la variable CHROME_PATH.")


def cmd_pdf(a):
    navegador = buscar_navegador()
    perfil = tempfile.mkdtemp(prefix="cv-pdf-")
    errores = 0
    try:
        for archivo in a.archivos:
            html = Path(archivo).resolve()
            if not html.exists():
                print(f"ERROR   no existe {archivo}")
                errores += 1
                continue
            destino_dir = Path(a.salida).resolve() if a.salida else html.parent
            destino_dir.mkdir(parents=True, exist_ok=True)
            pdf = destino_dir / (html.stem + ".pdf")
            if pdf.exists():
                pdf.unlink()
            orden = [navegador, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                     "--print-to-pdf-no-header", f"--user-data-dir={perfil}", f"--print-to-pdf={pdf}", html.as_uri()]
            try:
                subprocess.run(orden, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180, check=False)
            except subprocess.TimeoutExpired:
                print(f"ERROR   el navegador tardó demasiado con {html.name}")
                errores += 1
                continue
            if pdf.exists() and pdf.stat().st_size > 0:
                print(f"PDF     {pdf}  ({paginas(pdf) or '?'} páginas, {round(pdf.stat().st_size / 1024)} KB)")
            else:
                print(f"ERROR   no se generó el PDF de {html.name}")
                errores += 1
    finally:
        shutil.rmtree(perfil, ignore_errors=True)
    if errores:
        sys.exit(1)


def leer_pdf(ruta: Path) -> tuple[str, int]:
    try:
        from pypdf import PdfReader
        lector = PdfReader(str(ruta))
        return "\n".join((p.extract_text() or "") for p in lector.pages), len(lector.pages)
    except ImportError:
        pass
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(str(ruta))
        return "\n".join(p.get_text() for p in doc), doc.page_count
    except ImportError:
        raise Alto("Para leer PDF instala pypdf:  pip install pypdf")


def paginas(ruta: Path) -> int | None:
    try:
        return leer_pdf(ruta)[1]
    except Exception:
        return None


def cmd_texto(a):
    ruta = Path(a.archivo)
    if not ruta.exists():
        raise Alto(f"No existe {a.archivo}")
    texto, n = leer_pdf(ruta)
    print(f"== {ruta.name}: {n} páginas ==")
    print(texto.strip() or "(sin texto: el PDF es una imagen y un ATS no podría leerlo)")


def cmd_imagenes(a):
    ruta = Path(a.archivo).resolve()
    if not ruta.exists():
        raise Alto(f"No existe {a.archivo}")
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise Alto("Para convertir páginas en imágenes instala PyMuPDF:  pip install pymupdf")
    destino = Path(a.salida).resolve() if a.salida else ruta.parent
    destino.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(ruta))
    for i, pagina in enumerate(doc, start=1):
        png = destino / f"{ruta.stem}-p{i}.png"
        pagina.get_pixmap(dpi=a.dpi).save(str(png))
        print(f"PNG     {png}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cv_pdf.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pdf", help="HTML a PDF.")
    s.add_argument("archivos", nargs="+")
    s.add_argument("--salida", help="Carpeta de destino (por defecto, la del HTML).")
    s = sub.add_parser("texto", help="Texto y cantidad de páginas de un PDF.")
    s.add_argument("archivo")
    s = sub.add_parser("imagenes", help="Una imagen PNG por página.")
    s.add_argument("archivo")
    s.add_argument("--salida", help="Carpeta de destino (por defecto, la del PDF).")
    s.add_argument("--dpi", type=int, default=110)
    a = ap.parse_args(argv)
    try:
        {"pdf": cmd_pdf, "texto": cmd_texto, "imagenes": cmd_imagenes}[a.cmd](a)
    except Alto as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

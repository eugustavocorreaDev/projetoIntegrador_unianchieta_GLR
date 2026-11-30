"""Gera `pesquisa-abnt.pdf` a partir de `pesquisa.html` e preenche o sumário com as páginas.

Requisitos: Python 3.11+, `pip install pypdf` (num ambiente temporário, fora do repositório) e
o Microsoft Edge ou o Google Chrome instalado (usados em modo headless para imprimir o PDF).

    python docs/pesquisa-abnt/gerar_pdf.py
    python docs/pesquisa-abnt/gerar_pdf.py --browser "C:/caminho/do/msedge.exe"

O número impresso no canto superior direito é o número da página do PDF (a capa é a página 1 e
não mostra número, como manda a NBR 14724). Por isso a página de cada seção, lida no PDF, é o
número que entra no sumário. O script imprime o PDF, descobre a página de cada título e legenda,
grava os números no HTML e imprime de novo, até os números ficarem estáveis.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from pypdf import PdfReader

AQUI = Path(__file__).resolve().parent
HTML = AQUI / "pesquisa.html"
PDF = AQUI / "pesquisa-abnt.pdf"
MARCA_INICIO_TEXTO = "Documentações técnicas são, ao mesmo tempo"

NAVEGADORES_WINDOWS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
NAVEGADORES_PATH = ["msedge", "chrome", "google-chrome", "chromium", "chromium-browser"]


def achar_navegador(escolhido: str | None) -> str:
    candidatos = [escolhido, os.environ.get("BROWSER")]
    candidatos += NAVEGADORES_WINDOWS + [shutil.which(nome) for nome in NAVEGADORES_PATH]
    for caminho in candidatos:
        if caminho and Path(caminho).exists():
            return caminho
    sys.exit("Nenhum Edge ou Chrome encontrado. Use --browser CAMINHO.")


def imprimir_pdf(navegador: str, html_path: Path, pdf_path: Path) -> None:
    pdf_path.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as perfil:
        comando = [
            navegador,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--user-data-dir={perfil}",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ]
        subprocess.run(comando, check=True, timeout=180, capture_output=True)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        sys.exit("O navegador não gerou o PDF.")


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", html.unescape(texto))
    return re.sub(r"\s+", " ", texto).strip()


def texto_das_paginas(pdf_path: Path) -> list[str]:
    leitor = PdfReader(str(pdf_path))
    return [normalizar(pagina.extract_text() or "") for pagina in leitor.pages]


def titulo_de(codigo: str, id_alvo: str) -> str:
    """Texto do título ou da legenda cujo `id` é `id_alvo` (ou do h1 da seção com esse `id`)."""
    achado = re.search(rf'<(\w+)[^>]*\bid="{re.escape(id_alvo)}"[^>]*>', codigo)
    if not achado:
        raise KeyError(id_alvo)
    maiuscula = achado.group(1) == "section"  # o h1 das seções sai em caixa alta (CSS)
    if maiuscula:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", codigo[achado.end() :], re.S)
        trecho = h1.group(1) if h1 else ""
    else:
        fim = re.search(rf"</{achado.group(1)}>", codigo[achado.end() :])
        trecho = codigo[achado.end() : achado.end() + fim.start()] if fim else ""
    texto = normalizar(re.sub(r"<[^>]+>", "", trecho))
    return texto.upper() if maiuscula else texto


def descobrir_paginas(codigo: str, paginas: list[str]) -> dict[str, int]:
    inicio = next((i for i, t in enumerate(paginas) if normalizar(MARCA_INICIO_TEXTO) in t), None)
    if inicio is None:
        sys.exit("Não achei a primeira página do texto (a Introdução) no PDF.")
    resultado: dict[str, int] = {}
    for id_alvo in re.findall(r'data-for="([^"]+)"', codigo):
        alvo = titulo_de(codigo, id_alvo)
        for i in range(inicio, len(paginas)):
            if alvo in paginas[i]:
                resultado[id_alvo] = i + 1
                break
        else:
            print(f"AVISO: título não encontrado no PDF: {id_alvo!r} ({alvo})")
    return resultado


def gravar_numeros(codigo: str, numeros: dict[str, int]) -> str:
    def trocar(m: re.Match[str]) -> str:
        valor = numeros.get(m.group(2))
        return f"{m.group(1)}{valor if valor else '?'}</span>"

    return re.sub(r'(<span class="p" data-for="([^"]+)">)[^<]*</span>', trocar, codigo)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--browser", help="caminho do msedge.exe ou do chrome")
    args = parser.parse_args()
    navegador = achar_navegador(args.browser)

    anterior: dict[str, int] = {}
    for rodada in range(1, 5):
        imprimir_pdf(navegador, HTML, PDF)
        paginas = texto_das_paginas(PDF)
        codigo = HTML.read_text(encoding="utf-8")
        numeros = descobrir_paginas(codigo, paginas)
        print(f"Rodada {rodada}: {len(paginas)} páginas, {len(numeros)} títulos localizados")
        if numeros == anterior:
            break
        # write_bytes mantém o fim de linha LF (write_text trocaria por CRLF no Windows)
        HTML.write_bytes(gravar_numeros(codigo, numeros).encode("utf-8"))
        anterior = numeros
    else:
        sys.exit("Os números de página não estabilizaram; confira o HTML.")

    print(f"PDF final: {PDF.name}, {len(paginas)} páginas")
    for id_alvo, pagina in anterior.items():
        print(f"  {id_alvo:<10} página {pagina}")


if __name__ == "__main__":
    main()

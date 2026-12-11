"""Baixa a pagina e extrai o texto util (titulos, paragrafos e listas)."""

import requests
from bs4 import BeautifulSoup

from .config import MAX_CARACTERES_PAGINA, TIMEOUT_HTTP

CABECALHO = {"User-Agent": "Mozilla/5.0 (agente-editais-ia; estudo)"}


def coletar_texto(url):
    if url.lower().endswith(".pdf"):
        return ""  # PDFs ficam fora desta versao
    try:
        resposta = requests.get(url, headers=CABECALHO, timeout=TIMEOUT_HTTP)
        resposta.raise_for_status()
    except requests.RequestException:
        return ""
    sopa = BeautifulSoup(resposta.text, "html.parser")
    for lixo in sopa(["script", "style", "nav", "footer", "header", "aside"]):
        lixo.decompose()
    blocos = [el.get_text(" ", strip=True) for el in sopa.find_all(["h1", "h2", "h3", "p", "li", "td"])]
    texto = " ".join(b for b in blocos if len(b) > 30)
    return texto[:MAX_CARACTERES_PAGINA]

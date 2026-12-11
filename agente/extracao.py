"""Usa um LLM local (Ollama) para classificar a pagina e extrair campos em JSON."""

import json

import requests

from .config import MODELO, OLLAMA_URL

ESQUEMA = {
    "type": "object",
    "properties": {
        "e_edital": {"type": "boolean"},
        "sobre_ia": {"type": "boolean"},
        "titulo": {"type": "string"},
        "instituicao": {"type": "string"},
        "publico_alvo": {"type": "string"},
        "prazo_inscricao": {"type": "string"},
        "valor": {"type": "string"},
        "resumo": {"type": "string"},
    },
    "required": ["e_edital", "sobre_ia", "titulo", "instituicao", "publico_alvo",
                 "prazo_inscricao", "valor", "resumo"],
}

PROMPT = """Voce analisa paginas da web para encontrar editais e chamadas publicas.
Leia o texto e responda SOMENTE com JSON:
- e_edital: true se a pagina descreve UM edital/chamada publica especifico (de fomento, bolsa, pesquisa, inovacao ou premio). Noticia generica, lista de concursos ou portal de busca = false.
- sobre_ia: true se o tema principal envolve inteligencia artificial, aprendizado de maquina ou ciencia de dados.
- titulo, instituicao, publico_alvo, valor: curtos; use "nao informado" quando nao houver.
- prazo_inscricao: data final no formato AAAA-MM-DD, ou "nao informado".
- resumo: 1 ou 2 frases em portugues.
Nao invente informacao que nao esteja no texto.

TEXTO:
{texto}
"""


def extrair(texto, modelo=MODELO):
    resposta = requests.post(OLLAMA_URL, json={
        "model": modelo,
        "prompt": PROMPT.format(texto=texto),
        "format": ESQUEMA,
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    }, timeout=600)
    resposta.raise_for_status()
    return json.loads(resposta.json()["response"])

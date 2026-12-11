"""
Agente de editais de IA
=======================
Busca na web -> baixa as paginas -> LLM local classifica e extrai campos
-> filtra so editais de IA com inscricao aberta -> relatorio HTML + metricas.
"""

import re
import time
import unicodedata
from datetime import date

from agente.busca import buscar
from agente.coleta import coletar_texto
from agente.config import MODELO
from agente.extracao import extrair
from agente.relatorio import gerar


def prazo_aberto(prazo, hoje):
    try:
        return date.fromisoformat(prazo) >= hoje
    except ValueError:
        return None  # prazo nao informado


def chave_edital(dados):
    """Identifica o mesmo edital publicado em sites diferentes (ex.: 'Chamada 29/2026')."""
    texto = unicodedata.normalize("NFKD", dados["titulo"]).encode("ascii", "ignore").decode().lower()
    numero = re.search(r"\d{1,4}\s*/\s*20\d\d", texto)
    if numero:
        return re.sub(r"\s", "", numero.group())
    return re.sub(r"[^a-z0-9]", "", texto)[:60]


def main():
    inicio = time.time()
    hoje = date.today()

    print("1/3 Buscando...")
    links = buscar()
    print(f"    {len(links)} links unicos")

    editais, descartados, sem_texto = [], [], 0
    vistos = {}
    print(f"2/3 Lendo e classificando com {MODELO}...")
    for i, link in enumerate(links, 1):
        texto = coletar_texto(link["url"])
        if len(texto) < 300:
            sem_texto += 1
            descartados.append({**link, "motivo": "pagina sem texto util"})
            continue
        try:
            dados = extrair(texto)
        except Exception as erro:
            descartados.append({**link, "motivo": f"falha no LLM: {erro}"})
            continue
        aberto = prazo_aberto(dados["prazo_inscricao"], hoje)
        if not dados["e_edital"]:
            motivo = "nao e um edital especifico"
        elif not dados["sobre_ia"]:
            motivo = "edital fora do tema IA"
        elif aberto is False:
            motivo = f"prazo encerrado ({dados['prazo_inscricao']})"
        elif chave_edital(dados) in vistos:
            motivo = f"mesmo edital de outro link ({vistos[chave_edital(dados)][:50]})"
        else:
            vistos[chave_edital(dados)] = dados["titulo"]
            editais.append({**link, **dados, "prazo_aberto": aberto})
            print(f"    [{i}/{len(links)}] EDITAL: {dados['titulo'][:70]}")
            continue
        descartados.append({**link, "motivo": motivo})

    editais.sort(key=lambda e: (e["prazo_aberto"] is None, e["prazo_inscricao"]))
    minutos = (time.time() - inicio) / 60
    metricas = {
        "data": hoje.isoformat(),
        "modelo": MODELO,
        "links_encontrados": len(links),
        "paginas_sem_texto": sem_texto,
        "paginas_analisadas_pelo_llm": len(links) - sem_texto,
        "editais_ia_abertos": len(editais),
        "descartados": len(descartados),
        "minutos": round(minutos, 1),
    }
    print("3/3 Gerando relatorio...")
    gerar(editais, descartados, metricas)
    print(f"Pronto: {len(editais)} editais de IA em {minutos:.1f} min -> relatorio.html")


if __name__ == "__main__":
    main()

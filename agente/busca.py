"""Busca na web (DuckDuckGo) e remove links repetidos."""

from ddgs import DDGS

from .config import CONSULTAS, RESULTADOS_POR_CONSULTA


def buscar(consultas=CONSULTAS, por_consulta=RESULTADOS_POR_CONSULTA):
    vistos, resultados = set(), []
    with DDGS() as ddgs:
        for consulta in consultas:
            try:
                achados = ddgs.text(consulta, max_results=por_consulta, region="br-pt")
            except Exception as erro:  # busca falhou: segue para a proxima
                print(f"  busca falhou para '{consulta}': {erro}")
                continue
            for r in achados or []:
                url = r.get("href", "").split("#")[0]
                if url and url not in vistos:
                    vistos.add(url)
                    resultados.append({"titulo": r.get("title", ""), "url": url, "consulta": consulta})
    return resultados

"""Gera o relatorio HTML e o JSON com as metricas da execucao."""

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

RAIZ = Path(__file__).resolve().parent.parent


def gerar(editais, descartados, metricas, saida_html="relatorio.html", saida_json="resultado.json"):
    env = Environment(loader=FileSystemLoader(RAIZ / "templates"), autoescape=True)
    html = env.get_template("relatorio.html").render(editais=editais, descartados=descartados, m=metricas)
    Path(saida_html).write_text(html, encoding="utf-8")
    Path(saida_json).write_text(json.dumps(
        {"metricas": metricas, "editais": editais, "descartados": descartados},
        ensure_ascii=False, indent=2), encoding="utf-8")

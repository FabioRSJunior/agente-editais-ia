"""Parametros do agente. Ajuste aqui as buscas, o modelo e os limites."""

# Buscas direcionadas a fontes de editais de pesquisa e inovacao
CONSULTAS = [
    "chamada pública inteligência artificial 2026 inscrições abertas",
    "edital inteligência artificial bolsa pesquisa 2026",
    "CNPq chamada inteligência artificial 2026",
    "FINEP chamada pública inteligência artificial",
    "FAPESP chamada inteligência artificial 2026",
    "FAPEMIG chamada inteligência artificial 2026",
    "edital programa inovação inteligência artificial startups 2026",
]
RESULTADOS_POR_CONSULTA = 8

MODELO = "qwen3:8b"           # modelo local no Ollama
OLLAMA_URL = "http://localhost:11434/api/generate"
MAX_CARACTERES_PAGINA = 6000  # texto enviado ao LLM por pagina
TIMEOUT_HTTP = 15

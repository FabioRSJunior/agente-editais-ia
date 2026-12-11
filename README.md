# Agente de editais de IA com LLM local

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Ollama](https://img.shields.io/badge/LLM_local-Ollama-black)
![Qwen3](https://img.shields.io/badge/modelo-qwen3:8b-purple)
![BeautifulSoup](https://img.shields.io/badge/scraping-BeautifulSoup-green)

Um agente que **procura na web editais de Inteligência Artificial com inscrição aberta**, lê cada página com um LLM rodando no próprio computador e entrega um relatório só com o que interessa: título, instituição, público, prazo e valor.

## Problema

Editais de pesquisa e inovação em IA (CNPq, FINEP, FAPs, empresas) saem em dezenas de sites diferentes. Uma busca comum mistura chamadas reais com concursos públicos, notícias e portais agregadores, e o mesmo edital aparece repetido em vários lugares. Para saber o que está aberto, é preciso abrir página por página e ler.

**A primeira versão deste agente mostrou o tamanho do problema:** com uma única busca genérica e sem filtro, ela devolveu 5 páginas e **nenhuma era edital de IA**. Eram concursos públicos de saúde e o CNU, e em uma delas o LLM nem tinha texto para resumir.

## Solução

```
7 buscas direcionadas ─► links sem repetição ─► baixa e limpa o texto
      ─► LLM local classifica e extrai JSON ─► filtros ─► relatório HTML + métricas
```

| Etapa | Como | Arquivo |
|---|---|---|
| Busca | 7 consultas direcionadas a fomento (CNPq, FINEP, FAPESP, FAPEMIG, bolsas, inovação), resultados sem repetição | `agente/busca.py` |
| Coleta | baixa a página, remove menu/rodapé/scripts e mantém títulos, parágrafos, listas e tabelas | `agente/coleta.py` |
| Extração | LLM local via API do Ollama com **saída em JSON validada por esquema** (temperatura 0): `e_edital`, `sobre_ia`, título, instituição, público, prazo, valor, resumo | `agente/extracao.py` |
| Filtros | descarta o que não é edital, o que não é de IA, prazo vencido e o **mesmo edital publicado em sites diferentes** (pelo número da chamada, ex.: `29/2026`) | `main.py` |
| Relatório | HTML com indicadores, tabela ordenada por prazo e a lista de descartados com o motivo; `resultado.json` com tudo | `agente/relatorio.py` |

**Por que LLM local:** nenhum texto sai do computador e não há custo por chamada de API. O modelo pode ser trocado em `agente/config.py`.

## Resultado

| | Versão 1 | Versão 2 (este repositório) |
|---|---|---|
| Buscas | 1 genérica | 7 direcionadas |
| Links analisados | 5 | **40 únicos** (teste de dez/2026, em 17 s) |
| Editais de IA entre os resultados | **0 de 5** | editais reais já nos primeiros resultados: RHAE IA (CNPq nº 29/2026), bolsas de IC em IA ITA/Nubank, bolsas de IA Unicamp/Nubank (este em PDF, ainda não lido) |
| Saída do LLM | texto livre | JSON com campos fixos |
| Filtro de relevância e duplicatas | não | sim, com o motivo de cada descarte |

Exemplo real de extração feita pelo modelo local (`qwen3:8b`, ~19 s por página em CPU/GPU doméstica):

```json
{
  "e_edital": true,
  "sobre_ia": true,
  "titulo": "Edital de Bolsas de Iniciação Científica em Inteligência Artificial",
  "instituicao": "ITA, ITAEx e Nubank",
  "publico_alvo": "alunos de graduação do ITA",
  "prazo_inscricao": "nao informado",
  "valor": "nao informado"
}
```

O mesmo edital RHAE IA apareceu em 6 links de 5 sites diferentes (gov.br, agregadores e blogs). Por isso a remoção de duplicatas pelo número da chamada faz diferença no relatório final.

## Limitações e próximos passos

- **Tempo:** cerca de 19 s por página com um modelo de 8B no computador. Uma execução completa (≈40 páginas) leva uns 13 minutos; um modelo menor (`llama3.2`) é mais rápido, mas classifica pior.
- **PDFs ficam de fora** nesta versão, e muitos editais oficiais estão em PDF. O próximo passo é extrair o texto deles (ex.: `pypdf`).
- **O prazo depende do que está escrito na página.** Agregadores às vezes omitem a data, e o edital entra como "prazo não informado".
- Ainda falta uma avaliação formal (precisão e revocação) com um conjunto de páginas rotuladas à mão.
- Próximas ideias: rodar uma vez por semana e enviar só os editais novos por e-mail.

## Como rodar

Pré-requisitos: Python 3.11+ e [Ollama](https://ollama.com) instalado.

```bash
ollama pull qwen3:8b
pip install -r requirements.txt
python main.py          # gera relatorio.html e resultado.json
```

Buscas, modelo e limites ficam em `agente/config.py`.

## Origem

Evolução do Projeto 01 do repositório [Estudo_llms](https://github.com/FabioRSJunior/Estudo_llms), que continua lá na versão original.

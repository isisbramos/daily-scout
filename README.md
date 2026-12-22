# Daily Scout — AYA

![Daily Scout Pipeline](https://github.com/isisbramos/daily-scout/actions/workflows/daily-scout.yml/badge.svg)
![Security Audit](https://github.com/isisbramos/daily-scout/actions/workflows/security.yml/badge.svg)
![CodeQL](https://github.com/isisbramos/daily-scout/actions/workflows/codeql.yml/badge.svg)

Pipeline por trás da **AYA**, uma newsletter diária de tech & IA com curadoria automatizada e voz editorial própria. Roda sozinha todo dia via GitHub Actions: busca, filtra, cura com LLM, escreve e envia — sem intervenção manual.

📬 A newsletter em si: **[assineaya.com.br](https://assineaya.com.br)**

## Como funciona

```
sources/ (28 fontes habilitadas em sources_config.json)
    │   Reddit, HackerNews, Lobsters, TechCrunch, arXiv, blogs de labs de IA (Anthropic,
    │   OpenAI, DeepMind, Meta, Mistral, HuggingFace, Apple, GitHub...), fontes geográficas (Brasil,
    │   China, Rest of World)
    ▼
pre_filter.py
    │   dedup (URL + título cross-source, herdando o summary do item descartado) →
    │   filtro de recência → scoring por peso temático → diversidade de
    │   fonte/geografia/epistêmica → wild card zone
    ▼
article_fetch.py
    │   busca o início do artigo (excerpt) dos 10 primeiros itens; falha aberta
    ▼
DeepSeek (curate_and_write, em pipeline.py)
    │   saída estruturada (Pydantic) com anti-alucinação, injeção de memória
    │   editorial e guard de anti-redundância título↔corpo
    ▼
Jinja2 (render_email)  →  Buttondown (delivery.py)
    │
    ▼
memory_store.py (memória editorial) + vault_bridge.py (nota pro vault pessoal)
    + social_digest.py (leitura para post pessoal no LinkedIn, seg e qui, workflow separado)
```

Em paralelo, três sistemas auxiliares fecham o loop de qualidade:

- **`audit_agent.py`** — LLM-as-judge que audita uma edição por vez (alinhamento editorial, tom, diversidade, coerência do reasoning, false positives/negatives).
- **`content_report.py`** — relatório semanal que olha a *série* de edições: tendências de conteúdo, scorecard de qualidade agregado, e insights priorizados de como melhorar a AYA.
- **`feedback_join.py`** — junta o feedback de 1 clique (🔥/👍/😐) dos leitores com a memória editorial.
- **`click_join.py`** — traz os cliques por notícia: a ordem vai para a memória editorial, os totais só para o painel por e-mail.

## Estrutura do repositório

```
pipeline.py           # orquestra o pipeline principal (fetch → filter → curate → render → send)
sources/              # fontes plugáveis (BaseSource + SourceRegistry)
pre_filter.py         # dedup, scoring, diversidade
article_fetch.py      # trecho do artigo (excerpt) dos itens do topo, pro input do LLM
schemas.py            # schemas Pydantic da saída estruturada do LLM
llm_config.py         # modelo DeepSeek centralizado (1 lugar pra trocar)
delivery.py           # envio via Buttondown
memory_store.py       # memória editorial entre edições
vault_bridge.py       # ponte pro vault pessoal
social_digest.py      # leitura para post pessoal no LinkedIn 2x/semana, por e-mail (social/digest.py)
social_post.py        # publicação direta antiga no LinkedIn (desligada)
audit_agent.py        # LLM-as-judge por edição
content_report.py     # relatório semanal através das edições
feedback_join.py      # junta feedback dos leitores à memória
click_join.py         # junta a ordem dos cliques por notícia à memória
templates/            # template Jinja2 do e-mail
prompts/              # system instruction + template de curadoria (texto puro)
sources_config.json   # liga/desliga fontes sem mudar código
docs/                 # histórico de produto, arquitetura e decisões editoriais
scripts/              # scripts de validação manual (dry run local, sem LLM/Buttondown)
tests/                # suíte pytest
.github/workflows/    # cron diário, relatório semanal, post social, security audit, CodeQL
```

## Rodando localmente

```bash
cp .env.example .env
# preenche DEEPSEEK_API_KEY e BUTTONDOWN_API_KEY no .env

pip install -r requirements.txt        # dependências de produção
pip install -r requirements-dev.txt    # + pytest, python-dotenv, pillow (dev/scripts/testes)
```

Testar fetch + pre-filter + render **sem** chamar o LLM ou enviar e-mail:

```bash
python scripts/manual_dry_run.py
```

Rodar a suíte de testes:

```bash
pytest tests/
```

## CI/CD

| Workflow | Quando roda | O que faz |
|---|---|---|
| `daily-scout.yml` | disparo externo às 7h55 BRT (`workflow_dispatch`) + cron nativo 06:37 UTC como fallback | job `guard` (pula se a edição já saiu) + pipeline completo — busca, cura, envia a edição. Runbook: `ops/disparo-externo.md` |
| `content-report.yml` | semanal (sábado, 06:00 UTC) | gera o relatório de conteúdo em `reports/` |
| `social-digest.yml` | depois do pipeline (`workflow_run`); só age em segunda e quinta (BRT) | a AYA envia uma leitura estruturada em e-mail HTML responsivo (com fallback em texto simples) para apoiar um post pessoal da Isis; não gera o post nem muda a edição (`social_digest.py`, `social/digest.py`) |
| `social-post.yml` | só manual (agendamento desligado em 14/12/2026) | publicação direta antiga no LinkedIn, guardada para a fase de publicar sozinho |
| `site-archive.yml` | depois do pipeline + diário 18:00 UTC | atualiza a lista de edições do site |
| `prompt-replay.yml` | PR que toca `prompts/` ou `schemas.py` | replay main × PR e comentário no PR (revisor, não bloqueia o merge) |
| `security.yml` | semanal + PRs que tocam deps | `pip-audit` nas dependências |
| `codeql.yml` | semanal + push/PR em `.py` | análise estática (CodeQL) do código Python |
| `tests.yml` | semanal + push/PR em `.py` ou dependências | roda a suíte pytest (`tests/`) |

**PRs empilhados** (um PR com base na branch de outro): faça o merge um de cada vez e, antes do próximo, confira que a base dele virou `main`. Em 19/11 o #77 e o #78 foram mergeados nas branches intermediárias, não na `main`, e precisaram ser reaplicados no #79.

Dependências são gerenciadas via Dependabot (`.github/dependabot.yml`), com versões pinadas em `requirements.txt`/`requirements-dev.txt` — os bumps chegam como PR em vez de silenciosos.

## Mais contexto

**Onde está o produto hoje:** comece pelo painel de [`data/roadmap.md`](data/roadmap.md) (o que está planejado, em andamento, mergeado aguardando publicação, em produção em medição, avaliado ou aguardando decisão). O mapa completo de onde está cada verdade fica em [`CLAUDE.md`](CLAUDE.md).

Estado operacional: snapshot do pipeline a partir do código (`data/estado-atual.md`), roadmap (`data/roadmap.md`), onde medir cada métrica (`data/metricas.md`) e fila de ajustes editoriais (`data/fila-editorial.md`). Produto: visão, público e métricas em `context/produto.md`. Histórico: `docs/` tem a evolução técnica (`DOC_PROCESSO_DAILY_SCOUT.md`), a evolução editorial (`EDITORIAL_RETROSPECTIVE.md`), o estudo de fontes (`SOURCES_STUDY.md`) e os snapshots substituídos em `docs/historico/`.

> `data/estado-atual.md` e `data/roadmap.md` são escritos à mão a partir do código e não são travados por teste (exceto a contagem de fontes) — o código-fonte é sempre a referência final. A contagem de fontes acima é travada por `tests/test_docs_sync.py` contra `sources_config.json` — rode `python scripts/source_stats.py` pra conferir o número real.

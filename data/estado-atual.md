# Estado atual do pipeline

> last-reviewed: 2026-12-19 · Gerado a partir do código (`llm_config.py`, `sources_config.json`, `.github/workflows/`), não do `docs/historico/CURRENT_STATE.md` (esse é de maio e ficou parado). Quando este arquivo e o código discordarem, o código vence — rode `python scripts/source_stats.py` para a contagem real de fontes.

## Modelo

DeepSeek, modelo `deepseek-v4-flash` (via env var `DEEPSEEK_MODEL`, default em código), SDK OpenAI-compatível, endpoint `https://api.deepseek.com`. Thinking desligado (`DEEPSEEK_EXTRA_BODY`) para não consumir o orçamento de `max_tokens` com reasoning tokens. Centralizado em `llm_config.py`.

O judge (`audit_agent.py`) usa o mesmo modelo por padrão; pode trocar por env vars (`AUDIT_BASE_URL`/`AUDIT_MODEL`) sem tocar o código.

## Framework editorial

Versão v5.5.3 (calibração v5.5 de 17/11, PRs #66–#69) + achado do dia exige TESTE DE DECISÃO com SIM (#91, desde a edição de 04/12) + score fora do texto (#109, desde 10/12) + seção Lançamentos e memória da chamada (#121/#122, desde 20/12), em `prompts/curation_template.txt` + `prompts/system_instruction.txt`. Pipeline de curadoria:

| Step | O que faz |
| --- | --- |
| STEP 1 | AI Gate (obrigatório — sem ângulo de IA, não entra) |
| STEP 1.5 | Source Bias Check (blogs corporativos/pessoais) — exceção para arXiv e HuggingFace Papers, tratados como fonte primária |
| STEP 2 | Critérios acionáveis (pelo menos 2 de 3) |
| STEP 3 | Anti-signal expandido (funding sem produto, panorama sem evento, opinião sem evento, tema saturado na memória editorial) |
| STEP 4 | Ranking (main_find = mais acionável) |
| STEP 4.4 | LANÇAMENTOS — itens dos blogs oficiais de produto (`sources_config.json` → `launches`) vão para uma seção própria antes do Radar (até 4); só viram achado se mudam uma decisão já tomada (desde a ed. de 20/12, #122/#123) |
| STEP 4.5 | RADAR — early signals fora da seleção principal (0–2 itens) |
| STEP 4.75 | Checagem antibajulação — confere se a edição cobre produto/lançamento, pesquisa/dado e regulação/crítica |
| STEP 5 | Teste final (completion task) |

Pós-processamento: `validate_tone()` (hype detector léxico).

**Revisor final** (`final_reviewer.py`, Rec. 1 do plano de melhoria editorial): modo `shadow` em `sources_config.json` → `final_review.mode` — roda e só registra o veredito em `debug/edition_N_review.json`, não altera a edição. Promoção para `enforce` depende de medição (ver `data/roadmap.md`).

**Coerência depois dos filtros** (`coherence.py`): depois de todos os guards, se a Transmissão ou a chamada citam o que saiu da edição (main_find trocado pela repetição, barra do Reddit ou revisor em enforce, ou quick find removido), uma chamada curta ao LLM reescreve as duas, com as travas da chamada. Falha aberta: Transmissão no fallback; chamada que cita o que saiu é descartada e o assunto vira o título do achado. (19/12: antes só a Transmissão, e só na troca do destaque.)

**Memória editorial** (`memory_store.py` + `memory/editions.jsonl`): injeta as últimas edições no prompt e bloqueia quick_finds repetidos (overlap ≥2 entidades) e temas saturados.

## Fontes

28 fontes habilitadas em `sources_config.json` (confirme com `python scripts/source_stats.py`) + 1 desabilitada (`qwen_blog` — feed parado desde set/2025, blog migrou para site sem RSS, PR #46).

Pesos (`weight`) variam de 0.7 a 1.2 (`arxiv_ai` e `huggingface_papers` baixaram para 0.9 em 01/12; `anthropic_blog`, `openai_blog` e `github_blog` subiram para 1.2 em 03/12); `arxiv_ai` e `huggingface_papers` têm tier `T1` (pesquisa acadêmica original, isenta do STEP 1.5). Algumas fontes têm `recency_hours` próprio em vez do padrão de 24h: `apple_ml_research`, `github_blog`, `figma_releases`: 168h; `notion_releases`: 240h; `meta_ai_blog`, `ethan_mollick`, `claude_blog`, `google_ai_blog`: 72h. Como adicionar, trocar ou desligar uma fonte: `ops/fontes.md`.

## Pre-filter e scoring (`pre_filter.py` + `sources_config.json`)

- Recência: janela 24h, fallback mínimo 10 itens.
- Dedup: similaridade ≥ 0.7.
- Scoring: engagement (0.4) + recência com decay exponencial (0.3, constante 8) + diversidade de fonte (0.2) + categoria (0.1).
- `funding_penalty`: 0.5× no score de títulos de rodada/valuation/IPO sem lançamento de produto (Rec. 3) — rebaixa, não exclui.
- Caps: máx. 25% de itens da mesma fonte, máx. 30% de qualquer região geográfica.
- Wild card: 5 slots aleatórios do pool descartado.
- Saída: 40 itens para o LLM.

## Social posting

[2026-12-14] **Post do LinkedIn 2x por semana, por e-mail.** `social-digest.yml` roda depois do pipeline e só age em segunda (edições de sexta a segunda) e quinta (terça a quinta). A AYA escreve, na voz dela, um post curto que informa por cima e convida a assinar; a abertura ("As principais notícias de IA para Product Managers | <datas>") e o fechamento ("Eu sou a AYA…" + `assineaya.com.br`) são fixos no código. Quem escolhe as notícias é o código, não o LLM: cada achado do dia e quick find do período ganha pontos (achado do dia +2; rótulo P de decisão +3, C 0, T -2, com os rótulos de `debug/edition_N_labels.json` ou rotulados na hora pelo mesmo juiz do `decision_labels.py`), com no máximo 2 itens por edição e 1 por fonte; entram os 4 primeiros (`[RANK]` no log, lista no e-mail). Cliques e feedback ainda não entram (cliques não ficam no repo; feedback é por edição, semanal). O LLM só escreve. O convite final do LLM promete uma resposta prática que está numa edição; convite genérico ("mais contexto nas edições") é recusado. O post chega por e-mail (SMTP, secrets `SMTP_USER`, `SMTP_PASSWORD`, `DIGEST_EMAIL_TO`) e a Isis publica. Só lê o que o pipeline já gravou (`memory/editions.jsonl`, `vault-outbox/03-insights/`, `archive/editions.json`); não muda a edição. Registro em `memory/social_digests.jsonl` (também evita reenvio no mesmo dia). Prompt em `social/prompts/linkedin_digest.txt`, fora de `prompts/`.

A API do LinkedIn não cria rascunho (só publica), por isso a entrega é por e-mail. Meta: a AYA publicar sozinha, de preferência numa página dela (pede outro produto da API, com aprovação).

O caminho antigo continua desligado: `SOCIAL_ENABLED=false` no pipeline e `social-post.yml` sem agendamento desde 14/12 (publicava direto no perfil pessoal e nunca achava o artifact de outro run).

## Tracking de clique (Camada 2, ligado desde 07/12/2026)

`pipeline.py` tem um filtro Jinja `track` que embrulha as URLs dos achados num redirect rastreável, controlado por `TRACK_BASE_URL` (secret). Sem essa env var, devolve a URL crua.

**Ligado em 07/12/2026:** Apps Script v4 publicado na implantação existente, link de teste conferido na aba `clicks` e secret `TRACK_BASE_URL` criado. Vale a partir da edição de 08/12; conferir os primeiros cliques reais na revisão de sábado 12/12 (o resultado dessa conferência não está registrado no repo; a confirmar na aba `clicks`).

Desde 07/12/2026 o redirect é a página `r/index.html` do GitHub Pages (`https://assineaya.com.br/r/`): ela segue para a fonte na hora e manda o clique para o Apps Script (`logClick_`, aba `clicks`: edição, id do achado, público, fonte, claim_status, url, user agent). Nenhum dado de assinante é gravado. **Não aponte o secret para o Apps Script:** o web app roda num iframe sem permissão de navegar a página e o leitor cai numa tela em branco.

Para religar (já feito em 07/12), nesta ordem: (1) colar o `apps-script/Code.gs` no editor do Apps Script e publicar nova versão na implantação existente (a URL não muda); (2) abrir um link de teste `https://assineaya.com.br/r/?ed=0&id=teste&to=https://assineaya.com.br` e conferir a linha na aba `clicks`; (3) criar o secret `TRACK_BASE_URL` = `https://assineaya.com.br/r/`. Para desligar, apague o secret. Scanners de e-mail pré-visitam links: filtre pelo user agent e por rajadas antes de ler os números.

## Automação (GitHub Actions)

| Workflow | Trigger | O que faz |
| --- | --- | --- |
| `daily-scout.yml` | disparo externo 7h55 BRT via `workflow_dispatch` (setup em 16/11/2026, validado em 18/11; ver `ops/disparo-externo.md`) + cron nativo 06:37 UTC como fallback (atrasa 4,5–10h; desde 14/12 o guard conta o run de cron pelo dia agendado, #120) + manual | job `guard` (`scripts/edition_guard.py`: pula se a edição já está em `memory/editions.jsonl`, ou se o "transmissão parcial" do dia já saiu, em `memory/fallbacks.jsonl`, criado no primeiro fallback) → pipeline completo: busca → filtro → curadoria → envio. Persiste memória editorial, avisos e nota do vault de volta pro repo (cada passo isolado, `continue-on-error`). |
| `content-report.yml` | semanal, sábado 06:00 UTC (era segunda 12:00 UTC até 06/12/2026) + manual | junta feedback da planilha, baixa artifacts `debug-N` via `gh api` direto (de edições sem audit v2), roda o audit agent e os rótulos P/T/C, gera o relatório em `reports/`. Desde 19/12 também baixa as edições com audit de régua antiga (#127) e gera a seção 2c, checagem de cobertura (`coverage_check.py`, #128, sem LLM). [2026-12-19] Depois do #127 a reauditoria rodou, mas o passo da cobertura sobrescreveu as notas novas com as antigas; correção no PR #129, aguardando merge (`data/roadmap.md`). |
| `social-digest.yml` | depois do pipeline (`workflow_run`) + manual; só age em segunda e quinta (BRT) | post do LinkedIn por e-mail (ver Social posting acima). |
| `social-post.yml` | só manual (agendamento desligado em 14/12/2026) | publicação direta antiga no LinkedIn; guardada para a fase de publicar sozinho. |
| `site-archive.yml` | depois do pipeline (`workflow_run`) + diário 18:00 UTC + manual | atualiza a lista de edições do site (`scripts/build_archive.py`). |
| `prompt-replay.yml` | PR que toca `prompts/`, `schemas.py` ou o próprio workflow + manual | replay main × PR e comentário no PR (revisor, não bloqueia o merge; #112). |
| `security.yml` | semanal + PRs que tocam deps | `pip-audit`. |
| `codeql.yml` | semanal + push/PR em `.py` | CodeQL. |
| `tests.yml` | semanal + push/PR em `.py`/deps | `pytest tests/`. |

`DEBUG_SAVE=true` no `daily-scout.yml` salva `curation.json` + `items.json` em `debug/` por edição (consumido pelo audit agent).

## Dependências externas

DeepSeek (P0, curadoria), Buttondown (P0, entrega), GitHub Actions (P0, automação), cron-job.org (P0, disparo externo das 7h55; fallback no cron nativo), Reddit API (P1, 1 de 28 fontes), GitHub Pages (P2, site, feedback.html, archive e redirect `r/`), Google Sheets + Apps Script (P2, feedback e cliques), SMTP do Gmail (P2, e-mail do post do LinkedIn), Tavily (reservado para o deep dive, sem uso no código ainda), LinkedIn API (desligado — ver Social posting acima). O estado de secrets e serviços externos não é verificável no repo: confirme no GitHub e no painel de cada serviço.

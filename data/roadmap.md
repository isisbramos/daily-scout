# Roadmap

> last-reviewed: 2026-11-23 · Junta `docs/ROADMAP.md` e `docs/EDITORIAL_IMPROVEMENT_PLAN.md` no que ainda vale; os originais foram para `docs/historico/` como registro. Para o histórico completo de como cada coisa foi construída → `docs/historico/ROADMAP.md`, `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`, `docs/EDITORIAL_RETROSPECTIVE.md`, `docs/DOC_PROCESSO_DAILY_SCOUT.md`.

## Shipped — o que já está rodando

- **Pipeline v5.4** em produção (AI Gate + anti-hype + anti-opinion + revisor final em shadow) — detalhe completo em `data/estado-atual.md`.
- **23 fontes ativas**, em 3 ondas de expansão + ajustes pontuais (Apple ML Research e GitHub Blog entraram, Qwen Blog saiu — ver abaixo).
- **Migração DeepSeek** (de Gemini, abr/2026) — concluída, sem plano de reavaliar sem degradação documentada.
- **Memória editorial** (`memory_store.py`, jun/2026) — pipeline deixou de ser stateless; evita repetição de quick_finds e temas saturados.
- **Plano de melhoria editorial de out/2026** — as 6 recomendações (fonte por item, barra do main_find, funding penalty, revisor final em shadow, coerência na troca de destaque, investigação de fontes ociosas) estão **todas implementadas**. Detalhe de cada uma, incluindo o que ficou pendente de decisão, em `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`.
- **Rebrand AYA como entidade autônoma** (decidido 20/05) — concluído: avatar e paleta (verde neon `#22C55E` + charcoal `#0F172A`) estão em `templates/email.html`; naming consolidado em "AYA" só.
- **Nunca expor o modelo de LLM em comunicação pública** — regra aplicada em todo o texto voltado ao leitor.
- **Vault sync para `07-sinais/`** (PR #46) — notícias da edição passam a seguir a taxonomia do vault.

### Correção: Qwen Blog não é mais "fonte que nunca entra"

O `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md` (Rec. 5) lista `qwen_blog` como fonte que raramente entra por causa da janela de ranking de 24h, com `recency_hours: 72` como ajuste. Isso ficou obsoleto: desde o PR #46, `qwen_blog` está **desabilitado** em `sources_config.json` — o feed parou de existir (o blog migrou para um site sem RSS em set/2025). Não é mais uma questão de critério, é fonte morta.

## Now — frente editorial PM (recorte decidido em 15/11)

Uma mudança por vez, medida no Content Report seguinte (regra de produção em `CLAUDE.md`). Detalhe da decisão, critério e tensão do pilar 5 em `context/produto.md`.

| Data | Passo | Status |
| --- | --- | --- |
| 15/11/2026 | **Passo 1** — linha "→ No seu produto:" em cada achado (PR #51) | ✅ Em produção, em medição |
| 17/11/2026 | **Passo 1.1** — linha "→ No seu produto:" vira "→ No seu trabalho:" + proibição de inventar contexto (ver `context/produto.md`). **Reinicia a medição do passo 1** | ✅ Em produção (PR #63), em medição desde 18/11 |
| ~13/12/2026 | Fim da medição dos passos 1.1 + 2 + 2.1 + 2.2 (contada da 1ª edição com a v5.5.3, 18/11) | 🔜 Agendado |
| 17/11/2026 | **Passo 2** — TESTE DE DECISÃO no STEP 2 + calibração v5.5 do prompt (ver `context/editorial.md`) | ✅ Em produção (PR #66; ajuste do RADAR v5.5.1 no PR #67), em medição desde 18/11 |
| 17/11/2026 | **Passo 2.1 (v5.5.2)** — papers com resumo no input e regra por capacidade concreta (ver `context/editorial.md`) | ✅ Em produção (PR #68), em medição desde 18/11 |
| 17/11/2026 | **Passo 2.2 (v5.5.3)** — follow-up controlado no guard de repetição (ver `context/editorial.md`) | ✅ Em produção (PR #69), em medição desde 18/11 |
| 17/11/2026 | **Passo 2.3** — replay e lint de prompt (`scripts/prompt_replay.py`, `scripts/prompt_lint.py`), guard do radar sem link e resumo de ~650 caracteres. Sem texto de prompt alterado | ✅ Em produção (PR #71), desde 19/11 (ed. 242); a ed. 241 saiu com resumo de 320 caracteres e sem o guard do radar |
| 24/11/2026 | **Passo 1.2** — medição de relevância para PM: `decision_labels.py` rotula P/T/C e o Content Report ganha a seção 2b. Tooling: não muda a edição. Linha de base #234–#247 (42% P) | ✅ Mergeado em 24/11 (#85); falta calibrar o juiz |
| 01/12/2026 | **Passo 2 (pesos)** — `arxiv_ai` e `huggingface_papers` de 1,3 para 0,9 em `sources_config.json`. Parâmetro, não muda o prompt. Dry run do pool: pesquisa 8 → 5, top 10 sem paper | ✅ Mergeado em 01/12 (#88); medir 3 a 5 edições na seção 2b |
| 03/12/2026 | **Passo 2.5 (fontes)** — blogs oficiais de 0,8 para 1,2 e 4 fontes de lançamento (`claude_blog`, `google_ai_blog`, `figma_releases`, `notion_releases`). Parâmetro e fonte, não muda o prompt | 🔜 Em PR; medir 3 a 5 edições na seção 2b |
| 03/12/2026 | **Passo 2.6 (prompt)** — achado do dia exige TESTE DE DECISÃO com SIM; movimento de negócio sem efeito nomeado não é main_find (2 linhas em `curation_template.txt`). Sem replay | 🔜 PR em rascunho; falta replay (`scripts/prompt_replay.py`) |
| após 5 edições reais | **Passo 2.4** — limpeza do prompt (voltar ao tamanho de antes de 17/11, 4,5 mil palavras no `curation_template`), validada no replay contra a base. **Editorial congelado até lá** | ⏸ Planejado |
| jan/2027 | **Passo 3** — pilar 5 (IA, consciência e cultura), com exceção de evento âncora e máximo 1 item por edição | ⏸ Planejado |

### Diagnóstico de concentração por fonte

**23/11/2026** — diagnóstico feito nas 8 edições de 16 a 23/11 (#239–#246), lendo o HTML enviado (artifacts `edition-N` do Actions):

- **Apple ML Research:** 1 item em 8 edições (quick find da #244). Os 3 de 5 do dry run de 15/11 não se repetiram.
- **TechCrunch:** no máximo 2 por edição (#243 e #245), 7 itens no período.
- **Mais de 2 itens da mesma fonte:** 1 edição — #246, TechNode no achado, num quick find e no radar. Em 7 de 8 edições alguma fonte teve exatamente 2.
- **Radar com 2 itens da mesma fonte:** 0.
- **Menos de 3 quick finds:** 1 edição — #244 (2), porque o guard de repetição promoveu um quick find a achado.

Conclusão: a concentração da Apple foi efeito do domingo; a falta de trava na saída é real e apareceu em produção (#246), e o buraco nos quick finds também (#244), pelo mesmo mecanismo do dry run (guard remove/promove e nada repõe).

**Correção de higiene (23/11/2026, PR #84, sem mudar `prompts/`):** `pipeline.enforce_source_diversity` (no máximo 2 itens por fonte na edição e 1 por fonte no radar; prioridade achado > quick finds > radar) e `pipeline.refill_quick_finds` (completa até 3 quick finds com itens do radar, sem nova chamada de LLM). Replay nas 8 edições: mudaria só a #246 (sai o item TechNode do radar) e a #244 (o item do radar vira 3º quick find). Log: `[FONTE]` e `[PREENCHE]`. Entra separada do passo 1.1 na leitura do Content Report.

## Next — backlog não verificável só pelo código

Estes itens vêm do `docs/historico/ROADMAP.md` (maio/2026) e dependem de configuração fora do repo (Buttondown, secrets do GitHub) — o código não confirma se já foram feitos. Confirmar com a Isis antes de assumir o status:

- Sequência de welcome email no Buttondown (copy já escrito, segundo o roadmap antigo).
- Ativar analytics do Buttondown (open rate / CTR) — pré-requisito para medir as métricas em `data/metricas.md`.
- Reativar social posting: verificar secrets `LINKEDIN_ACCESS_TOKEN`/`LINKEDIN_PERSON_URN` e trocar `SOCIAL_ENABLED` para `true` em `daily-scout.yml` (hoje é `false` — confirmado no código).

### Achado da revisão dos PRs #17/#18 (Dependabot)

`social-post.yml` usa `actions/download-artifact` sem `run-id`, então só procura artifacts do próprio run — nunca vai encontrar o artifact `edition-N` que o `daily-scout.yml` subiu num run diferente. Isso já falha hoje (confirmado no log do run de 14/11: "Artifact not found for name: edition-237") e é independente da versão da action — não é um risco introduzido pelo bump, mas o motivo real de o social posting nunca ter saído do papel mesmo com `SOCIAL_ENABLED=true` em algum teste futuro. Precisa de `run-id` + `github-token` (ou outra estratégia) para funcionar entre workflows.

## Later — apostas de médio/longo prazo

Sem mudança desde o `docs/historico/ROADMAP.md`: monetização (500+ subs ativos, open rate > 40%), weekly digest para leitores inativos, personalização por persona (dev vs. PM — parcialmente endereçada pelo recorte de 15/11), API/dados abertos, edição multi-idioma. Nenhuma tem trabalho iniciado.

## O que não está no roadmap (e por quê)

| Item | Decisão |
| --- | --- |
| App mobile | Distribuição via email é suficiente na fase atual. |
| Curadoria humana em cima da AYA | Negaria o pressuposto do produto. |
| Mudar de DeepSeek agora | Stack atual funciona; reavaliar só com degradação documentada. |
| Aumentar frequência (> 1x/dia) | Mais frequência sem mais subscribers = mais custo sem mais impacto. |
| Substack/social como canal primário | AYA tem domínio próprio; canais externos são distribuição, não sede. |

# Roadmap

> last-reviewed: 2026-12-19 · Junta `docs/ROADMAP.md` e `docs/EDITORIAL_IMPROVEMENT_PLAN.md` no que ainda vale; os originais foram para `docs/historico/` como registro. Para o histórico completo de como cada coisa foi construída → `docs/historico/ROADMAP.md`, `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`, `docs/EDITORIAL_RETROSPECTIVE.md`, `docs/DOC_PROCESSO_DAILY_SCOUT.md`.

## Shipped — o que já está rodando

- **Pipeline v5.5.3 + passo 2.6** em produção (AI Gate + anti-hype + anti-opinion + TESTE DE DECISÃO + revisor final em shadow) — detalhe completo em `data/estado-atual.md`.
- **28 fontes ativas** (contagem real: `python scripts/source_stats.py`), em 3 ondas de expansão + ajustes pontuais (Apple ML Research e GitHub Blog entraram, Qwen Blog saiu — ver abaixo; 4 fontes de lançamento de produto entraram em 03/12; `meta_ai_blog` trocou de feed em 06/12). Processo para mexer em fonte: `ops/fontes.md`.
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
| 03/12/2026 | **Passo 2.5 (fontes)** — blogs oficiais de 0,8 para 1,2 e 4 fontes de lançamento (`claude_blog`, `google_ai_blog`, `figma_releases`, `notion_releases`). Parâmetro e fonte, não muda o prompt | ✅ Mergeado em 03/12 (#90); medir 3 a 5 edições na seção 2b |
| 09/12/2026 | **Passo 2.3.1** — replay automático em PR que toca `prompts/` ou `schemas.py` (`.github/workflows/prompt-replay.yml`): main × PR, 2 execuções por entrada, comentário único no PR com veredito e tabela. Revisor, não bloqueia o merge. Calibração no próprio PR (mesmo prompt dos dois lados): variação abaixo de ~1 por execução é ruído | ✅ Mergeado em 09/12 (#112) |
| 03/12/2026 | **Passo 2.6 (prompt)** — achado do dia exige TESTE DE DECISÃO com SIM; movimento de negócio sem efeito nomeado não é main_find (2 linhas em `curation_template.txt`). Sem replay | ✅ Mergeado em 03/12 (#91), em produção desde a edição de 04/12; **entrou sem replay** (`scripts/prompt_replay.py`); replay retroativo opcional desde o #112 (precisaria de uma base anterior ao #91, que o workflow ainda não aceita) |
| 19/12/2026 | **Passo 2.7 (seção)** — seção LANÇAMENTOS antes do Radar: itens dos blogs oficiais de produto (`sources_config.json` → `launches`) chegam ao LLM com `"launch": true` e vão para a seção (até 4, uma linha cada); só viram achado se mudam uma decisão já tomada (preço, plano, limite, descontinuação, política de dados, Brasil). Decisão da Isis em 19/12, no lugar de limitar essas fontes (fatia nos achados foi de 8% para 33% depois do 2.5). Prompt + código + template; PR separado da memória da chamada. Complemento (#123, código, sem prompt): trava por título tira guia, tutorial, parceria, programa, acordo, investimento, contratação e governo da seção | ✅ Mergeado em 19/12 (#122 + #123), em produção desde a edição de 20/12; medir a fatia dos blogs oficiais nos achados e `[LANÇAMENTO]` no log |
| 19/12/2026 | **Passo 2.8 (chamada)** — memória da chamada: `editions.jsonl` guarda a `headline` que o leitor viu; o bloco de memória mostra as últimas 14 chamadas com a regra de não reusar imagem nem expressão (regra 6 do `edition_headline`); `headline_problem` descarta chamada que repete duas palavras de conteúdo seguidas de uma chamada recente. Motivo: 5 de 20 chamadas usavam "sai/saem do chat" | ✅ Mergeado em 19/12 (#121), em produção desde a edição de 20/12; medir chamadas repetidas e `[HEADLINE]` no log |
| 19/12/2026 | **Passo 2.9 (coerência)** — chamada e Transmissão reescritas quando citam notícia que saiu depois da curadoria (achado trocado ou quick find removido). Só código em `coherence.py` + `prompts/intro_rewrite_prompt.txt` (prompt da reescrita, não o da curadoria) | ✅ Mergeado em 19/12 (#125), em produção desde a edição de 20/12; medir `Coerência` no log |
| 20/12/2026 | Contagem do freeze recomeça: #121 e #122 mudam `prompts/` e entram juntos com #123 e #125 (este só no prompt da reescrita), então são medidos juntos. 5 edições medidas = ed. de 20/12 a 24/12 | 🔜 Em medição |
| após 5 edições reais | **Passo 2.4** — limpeza do prompt (voltar ao tamanho de antes de 17/11, 4,5 mil palavras no `curation_template`), validada no replay contra a base. **Editorial congelado até lá** | ⏸ Planejado |
| jan/2027 | **Passo 3** — pilar 5 (IA, consciência e cultura), com exceção de evento âncora e máximo 1 item por edição | ⏸ Planejado |

### Pauta repetida entre edições (19/12/2026)

- **Mudança desejada:** edições seguidas não podem soar iguais na chamada nem no ângulo dos achados, e a chamada e a Transmissão só falam do que está na edição.
- **Motivo / hipótese:** a Isis achou a 270 e a 271 iguais ("agentes dentro dos softwares"). Causas: a chamada não era guardada (5 de 20 usavam "sai do chat", e o próprio prompt ensinava esse exemplo); os blogs oficiais foram de 8% para 33% dos achados depois do passo 2.5; os filtros que rodam depois da IA tiravam notícias sem refazer a chamada. Agrupar temas por família foi descartado: "agentes" ficaria saturado em 15 de 16 edições.
- **Estado atual:** em produção desde a edição de 20/12, em medição (passos 2.7, 2.8 e 2.9 na tabela acima).
- **Próximo passo:** conferir a edição de 20/12 (`[HEADLINE]`, `[LANÇAMENTO]`, `Coerência` no log) e medir as 5 edições de 20 a 24/12 no Content Report de 26/12.
- **Critério de conclusão:** nenhuma chamada repetindo expressão das 14 anteriores; fatia dos blogs oficiais nos achados bem abaixo dos 33% (meta a validar com a Isis), com os lançamentos na seção própria; nenhuma Transmissão ou chamada citando item que saiu. Se a seção virar lista sem curadoria, reconsiderar o teto de 4.
- **Referências:** PRs #121, #122, #123, #125; `data/fila-editorial.md` (entradas de 19/12).

### Revisão de feedback das ed. 245–260 (07/12/2026)

Leitor real (ed. 257 e 260) e LLM-as-a-judge; detalhe em `data/fila-editorial.md`. Higiene e tooling andam em paralelo; a mudança editorial entra na fila, uma por vez.

| Item | Tipo | Status |
| --- | --- | --- |
| **C** — regra no prompt: a Transmissão só nomeia tema que tenha item publicado (o guard `[INTRO]` em código pegava 1 de 4 casos) | Editorial (prompt, replay) | ⏸ Regra de prompt decidida em 07/12. Desbloqueado: o PR do C já roda o replay sozinho (#112) contra a main atual |
| **E** — linha do link mostra o título original da peça | Higiene (template) | ✅ Mergeado em 07/12 (#101) |
| **A** — `audit_agent.py` usa o TESTE DE DECISÃO na dimensão Editorial e nos false negatives; re-auditar 245+ | Tooling | 🔄 Régua `v2` mergeada em 14/12 (#119). A re-auditoria de 245+ **não rodou** no relatório de 19/12: o workflow pulava o download dos artifacts de toda edição que já tinha audit, então só 266–272 ficaram em v2. Correção no `content-report.yml` (19/12, #127). A execução seguinte re-auditou 245–265, mas o passo da cobertura (#128) extraiu o zip inteiro dos artifacts 266–272, que levam cópias dos audits v1, e sobrescreveu os v2 antes do commit. Segunda correção: extrair só os arquivos da própria edição. Rodar o relatório de novo à mão logo depois do merge, porque os artifacts `debug-NNN` duram 30 dias (245 vence em ~22/12). Notas Editorial/overall de v1 e v2 não são comparáveis |
| **G** — separar o voto da Isis do voto de leitor no feedback | Tooling | ⏸ Planejado |
| **D** — quick finds com a mesma régua do achado do dia | Editorial (prompt, replay) | ⏸ Depois do C medido |
| **B** — revisor final: calibrar contra o audit realinhado (hoje aprova tudo) | Tooling | ⏸ Depois do A |
| **F** — preço e comparativo em lançamento de modelo | Feature | ⏸ Dentro do deep dive (marco agente) |
| **H** — checagem de cobertura: lançamentos da semana nos agregadores (Google News pt-BR/en-US, HN) que não chegaram à curadoria; seção 2c do Content Report (`coverage_check.py`) | Tooling | 🔄 Mergeado em 19/12 (#128, aprovada em 06/12). 1ª execução (19/12): 349 manchetes "fora", quase todas nota de um veículo só; ajuste no mesmo dia conta só notícia com 3+ veículos e exclui "launches probe" e afins. Sem LLM, não muda a edição. Casamento por palavras do título: lista de candidatos a conferir. Limite: só os ~40 itens pré-filtrados de cada edição ficam guardados, então não distingue "nunca entrou no pool" de "cortado no pré-filtro" |

### Feedback de leitor da ed. 262 (09/12/2026)

Leitor de fora, head de TI (Tech Operator, o público primário). Pediu texto mais direto, apontou a notícia duplicada e sugeriu personalização. Análise e RICE no artifact "Feedback Rafa, backlog" (projeto do Claude). Os três primeiros itens entraram no mesmo dia e valem desde a ed. de 10/12; na leitura do Content Report, eles contam juntos.

| Item | Tipo | Horizonte | Status |
| --- | --- | --- | --- |
| **B1** — destaque promovido saía com o texto duplicado no corpo e nos bullets (`promote_quick_find_to_main`; 17 de 97 notas do vault) | Higiene (código) | Shipped | ✅ #108, 09/12 |
| **Q1** — score, pontos e "apareceu em N fontes" fora do texto do leitor; guard `[SCORE]` | Editorial (prompt) | Shipped | ✅ #109, 09/12. **Entrou sem replay**; replay retroativo junto com o do #91 |
| **Q2** — rótulo do callout vira "O que muda pra você?" (só display, o marcador do LLM segue "→ No seu trabalho:") | Template | Shipped | ✅ #110, 09/12 |
| **Q3** — explicação de termo ("o que é X") sai do corpo e vira nota curta no rodapé. Tensão: o `system_instruction.txt` manda explicar para quem não é da área (Builder-Adjacent); o `context/produto.md` põe explainer introdutório como anti-persona | Editorial (prompt + schema + template, replay) | Now, na fila | ⏸ A decidir; candidata a próxima mudança editorial depois do C |
| **Q4** — pergunta de interesse no cadastro ou no welcome (tags no Buttondown) | Buttondown, fora do repo | Now | ⏸ Planejado; depende de confirmar se o welcome existe (ver "backlog não verificável") |
| **M1** — macro-temas fixos (6 a 8) atribuídos a cada item. Hoje `themes` é livre e por edição, só para saturação | Tooling, não muda a edição | Next | ⏸ Planejado; base para M2 a M5 |
| **M2** — "O que ficou de fora": 3 itens bem pontuados que não entraram, iguais para todos, com clique rastreado (#102). Primeiro loop de aprendizado e fonte de false negatives para o audit | Template + pipeline | Next (jan/2027) | ⏸ Planejado; depois do deep dive em shadow |
| **M3** — segmentos por persona (PM, eng, liderança): 1 curadoria por dia e a linha "→" reescrita por segmento | Pipeline + Buttondown pago | Later | ⏸ Gate de personalização (250 engaged subs, 90 dias) |
| **M4** — "isso me interessa" vira memória por leitor | Agente | Later | ⏸ Depende de M1, M2 e M3 |
| **M5** — hiper-personalização 1:1 (LinkedIn, hobbies, área): só com interesse autodeclarado e consentimento (LGPD), sem scraping | Aposta | Later | ⏸ Gate de personalização + API do Buttondown (free só até 100 assinantes) |

### Diagnóstico de concentração por fonte

**23/11/2026** — diagnóstico feito nas 8 edições de 16 a 23/11 (#239–#246), lendo o HTML enviado (artifacts `edition-N` do Actions):

- **Apple ML Research:** 1 item em 8 edições (quick find da #244). Os 3 de 5 do dry run de 15/11 não se repetiram.
- **TechCrunch:** no máximo 2 por edição (#243 e #245), 7 itens no período.
- **Mais de 2 itens da mesma fonte:** 1 edição — #246, TechNode no achado, num quick find e no radar. Em 7 de 8 edições alguma fonte teve exatamente 2.
- **Radar com 2 itens da mesma fonte:** 0.
- **Menos de 3 quick finds:** 1 edição — #244 (2), porque o guard de repetição promoveu um quick find a achado.

Conclusão: a concentração da Apple foi efeito do domingo; a falta de trava na saída é real e apareceu em produção (#246), e o buraco nos quick finds também (#244), pelo mesmo mecanismo do dry run (guard remove/promove e nada repõe).

**Correção de higiene (23/11/2026, PR #84, sem mudar `prompts/`):** `pipeline.enforce_source_diversity` (no máximo 2 itens por fonte na edição e 1 por fonte no radar; prioridade achado > quick finds > radar) e `pipeline.refill_quick_finds` (completa até 3 quick finds com itens do radar, sem nova chamada de LLM). Replay nas 8 edições: mudaria só a #246 (sai o item TechNode do radar) e a #244 (o item do radar vira 3º quick find). Log: `[FONTE]` e `[PREENCHE]`. Entra separada do passo 1.1 na leitura do Content Report.

## Next — marco: de agentic workflow para agente (decidido em 07/12)

Hoje o LLM decide dentro de cada etapa, mas a ordem das etapas é fixa em código. O marco é a AYA decidir as próprias ações num loop. O primeiro passo é o **deep dive autônomo**. Ainda falta o plano técnico, e nada aqui muda a edição enquanto estiver em shadow.

**Onde entra no pipeline.** `curate_and_write` escolhe e escreve numa chamada só, então não existe um momento entre "achei relevante" e "escrevi". Por isso o deep dive entra **depois da curadoria**, numa etapa própria (ex.: `deep_dive.py`). A AYA olha os itens que escolheu, decide em quais vale pesquisar e reescreve só esses. Separar julgar de escrever mexeria em `prompts/` e quebraria o freeze editorial, então essa opção ficou de fora.

**A AYA decide por critério, não por regra.** Três sinais vão para ela como contexto: `claim_status`, `cross_source_count` e se o item tem excerpt. Eles não disparam a busca. Um `if` do tipo "especulativo + 1 fonte → pesquisa" continuaria sendo workflow. A Isis dá o critério, por exemplo "pesquise quando a notícia pode mudar o roadmap de quem faz produto mas falta informação para afirmar isso com segurança", com princípios e exemplos de casos bons e ruins. A decisão em cada caso é da AYA, inclusive pesquisar um item confirmado. Como já acontece hoje, a Isis não edita a edição: ajusta o texto do critério a partir do decision log.

**Por que até 3 buscas por notícia.** Cada busca tem uma função, seguindo a regra jornalística de que um fato se sustenta com a fonte primária ou com duas fontes independentes:
1. **Fonte primária:** anúncio oficial, paper, documento.
2. **Confirmação independente:** outro veículo, que não seja uma cópia do primeiro.
3. **Contexto ou contraponto:** alguém desmentiu, questionou ou dá a escala do fato?

A AYA para assim que a função fecha. Se a primeira busca já acha o anúncio oficial, as outras podem não rodar. O teto por edição segue a mesma conta (itens candidatos × 3) e começa folgado no shadow. Depois, o log mostra quantas vezes cada busca mudou o texto de fato: se a 3ª quase nunca muda nada, ela é cortada. O limite passa a ter dado por trás.

**Guardrails.** Feature flag em `sources_config.json` (`off` | `shadow` | `enforce`), igual ao `final_review`. Se a busca falhar ou o budget estourar, a notícia segue como hoje: falha aberta, a edição nunca deixa de sair. Fontes de baixa qualidade são descartadas e a fonte primária tem prioridade.

**Decision log.** Um arquivo por edição em `debug/`, ao lado do `edition_N_review.json`. Para cada notícia, registra se pesquisou, por quê, o que buscou, o que achou e o texto antes e depois.

**Medição.** No shadow, a edição sai exatamente como hoje e a versão aprofundada fica guardada ao lado para comparar profundidade, precisão e utilidade para quem faz produto. O shadow não entra na contagem do freeze, porque não muda o que o leitor recebe.

**Ordem.**
0. ~~Instrumentar o uso de tokens e a latência por chamada de LLM.~~ **Feito em 07/12 (PR #95):** `llm_usage.py`, resumo por edição em `memory/llm_usage.jsonl`. Com ~1 semana de dados, propor o teto de buscas por edição.
1. ~~Escolher a API de busca.~~ **Feito em 07/12:** Tavily (plano gratuito com 1.500 créditos/mês, conferido pela Isis na página da Tavily); chave no secret `TAVILY_API_KEY`.
2. Plano técnico aprovado pela Isis: arquivos afetados, trade-offs, riscos.
3. PR com `deep_dive.py` em `shadow`.
4. Alguns dias de shadow lendo o decision log, depois a decisão de ir para `enforce`.
5. Registrar como marco editorial: changelog do produto e, se fizer sentido, uma nota para os leitores na própria edição.

## Next — distribuição: post do LinkedIn (decidido em 14/12)

**O que é.** Duas vezes por semana a AYA escreve um post curto para o LinkedIn com as notícias de IA mais importantes para PMs no período. Segunda cobre as edições de sexta a segunda; quinta cobre de terça a quinta. É uma vitrine: informa por cima, abre o apetite e convida a assinar. Não muda nada nas edições. Como funciona hoje: `data/estado-atual.md` → Social posting.

**Decisões da Isis (14/12).**
- A voz é sempre da AYA. O post nunca se passa pela Isis (`context/marca.md`: a marca não orbita a fundadora).
- Por enquanto o post chega por e-mail e a Isis publica. A meta é publicar automaticamente.
- Abre com uma linha fixa que fala com o público e dá a data: "As principais notícias de IA para Product Managers | <datas>".
- O convite final precisa ter valor: promete uma resposta prática que está numa edição. "Cada um tem mais contexto nas edições" foi rejeitado (pouco chamativo).
- Fecha com uma linha sobre a AYA e o convite para assinar (fixo no código).
- Quem escolhe as notícias é o código (ranking P/T/C), não o LLM.

**Por que e-mail e não rascunho.** A API do LinkedIn para perfil pessoal só publica; não cria rascunho visível no app. Token de 60 dias sem renovação automática para quem não é parceiro. Estudo completo no Claude Doc "Estudo: post no LinkedIn a cada edição da AYA".

**Ordem.**
0. ~~Isis cria os secrets `SMTP_USER` e `SMTP_PASSWORD` (senha de app do Gmail), mergeia o PR #118 e roda o workflow em preview.~~ **Feito:** #118 mergeado em 14/12; secrets criados em 19/12. Os posts de 14/12 e 17/12 foram gerados, mas o e-mail falhou por falta dos secrets; o de 17/12 foi reenviado à mão em 19/12 e chegou. Daqui em diante roda sozinho, segunda e quinta (próximo: 21/12).
1. **Agora.** Primeiros 4 a 5 posts (17/12 a ~31/12): quando a Isis mudar algo antes de publicar, ela cola aqui o texto publicado; a diferença para o original mostra o que corrigir. As notas viram ajuste do prompt (`social/prompts/linkedin_digest.txt`) e do ranking.
2. Cliques por notícia no ranking. Os cliques já são gravados na aba `clicks` da planilha (PR #102), mas não chegam ao repo. Puxar para o repo (como o `feedback_join.py` faz com os votos) e dar peso no ranking.
3. Medir o canal: link do post com `utm_source=linkedin` e conferir no Buttondown se os assinantes novos vêm do LinkedIn (métrica de Growth em `context/produto.md`).
4. Página da AYA no LinkedIn e publicação automática: pesquisar o produto da API para páginas (pede aprovação) ou uma ferramenta de agendamento com API (ex.: Typefully). Só depois de o texto estar estável.



Estes itens vêm do `docs/historico/ROADMAP.md` (maio/2026) e dependem de configuração fora do repo (Buttondown, secrets do GitHub) — o código não confirma se já foram feitos. Confirmar com a Isis antes de assumir o status:

- Sequência de welcome email no Buttondown (copy já escrito, segundo o roadmap antigo).
- Ativar analytics do Buttondown (open rate / CTR) — pré-requisito para medir as métricas em `data/metricas.md`.
- [2026-12-14] Social: substituído pelo post bissemanal do LinkedIn (seção "Next — distribuição" acima). O caminho antigo (`SOCIAL_ENABLED`, `social-post.yml`) segue desligado.

### Achado da revisão dos PRs #17/#18 (Dependabot)

`social-post.yml` usa `actions/download-artifact` sem `run-id`, então só procura artifacts do próprio run — nunca vai encontrar o artifact `edition-N` que o `daily-scout.yml` subiu num run diferente. Isso já falha hoje (confirmado no log do run de 14/11: "Artifact not found for name: edition-237") e é independente da versão da action — não é um risco introduzido pelo bump, mas o motivo real de o social posting nunca ter saído do papel mesmo com `SOCIAL_ENABLED=true` em algum teste futuro. Precisa de `run-id` + `github-token` (ou outra estratégia) para funcionar entre workflows. [2026-12-14] Resolvido por outra estratégia: o `social-digest.yml` não baixa artifact, lê o que o pipeline já commitou (`memory/editions.jsonl`, `vault-outbox/`), e o `social-post.yml` perdeu o agendamento.

## Later — apostas de médio/longo prazo

Sem mudança desde o `docs/historico/ROADMAP.md`: monetização (500+ subs ativos, open rate > 40%), weekly digest para leitores inativos, personalização por persona (dev vs. PM — parcialmente endereçada pelo recorte de 15/11; desde 09/12 detalhada em M3–M5, "Feedback de leitor da ed. 262"), API/dados abertos, edição multi-idioma. Nenhuma tem trabalho iniciado.

## O que não está no roadmap (e por quê)

| Item | Decisão |
| --- | --- |
| App mobile | Distribuição via email é suficiente na fase atual. |
| Curadoria humana em cima da AYA | Negaria o pressuposto do produto. |
| Mudar de DeepSeek agora | Stack atual funciona; reavaliar só com degradação documentada. |
| Aumentar frequência (> 1x/dia) | Mais frequência sem mais subscribers = mais custo sem mais impacto. |
| Substack/social como canal primário | AYA tem domínio próprio; canais externos são distribuição, não sede. |

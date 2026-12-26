# AYA — router

Leia este arquivo antes de qualquer outro. Ele diz o que existe no repo, onde está a verdade de cada assunto e quando ler cada coisa. Não varra o repo inteiro: abra só o que o assunto pede.

- [2026-12-25] Antes de editar, leia [AGENTS.md](AGENTS.md) para coordenar branches, PRs e documentos compartilhados entre agentes.

## O que é a AYA

Newsletter diária de tech & IA, curada e escrita por uma persona de IA. O pipeline roda sozinho todo dia às 7h55 BRT (GitHub Actions), cura com LLM e envia pelo Buttondown. Site: assineaya.com.br (GitHub Pages).

**Naming:** a marca é só **AYA**. "Daily Scout", "AYA's Daily" e "AYA's Daily Scout" são nomes legados (nome do repo, arquivos antigos). Nunca use em texto novo.

## Estado em 1 minuto

> last-reviewed: 2026-12-25 (identidade editorial). Atualize esta seção sempre que algo aqui mudar.

- **Identidade editorial (26/12):** [desenho concluído](context/identidade/README.md) nas etapas 1 a 13. Acompanhar as [dez entregas da etapa 14](data/roadmap.md#implementação-da-inteligência-editorial). LAB integrada (#149 e #151), primeira cópia recebida após reexecução (#279), impacto em avaliação. [Protocolo v1](context/identidade/protocolo-comparacao.md) aprovado. [Preparação técnica](context/identidade/implementacao.md#preparação-técnica-da-etapa-14) com [captura offline da curadoria](scripts/prompt_snapshot.py) na T1. [T2.4](context/identidade/implementacao.md#t24--integridade-da-coleta-e-rastreabilidade) testa diagnóstico por comunidade e registro compacto em simulação. Não usar hipóteses como revisão. Consultar os quatro estados no roadmap antes de avançar.
- **Visão do produto por estado** (planejado, em andamento, mergeado aguardando publicação, em produção em medição, avaliado, aguardando decisão, pausado) e **próxima decisão**: painel no topo de `data/roadmap.md`. Esta seção é só o resumo técnico; não copie o painel para cá.
- **Medição da qualidade (21/12):** judge com régua v2 (#119, 14/12); reauditoria corrigida (#127, #129) e conferida no Content Report de 21/12: ed. 245–274 todas na v2, overall 2,8, sem tendência. Use esse relatório como linha de base, não o de 19/12 (misturava réguas). Régua v2.1 (#135) confirmada nas edições 273 a 279. [Balanço de 26/12](data/roadmap.md#balanço-editorial-de-26122026) com pendências de calibração e cobertura. [23/12] P/T/C calibrado só pelo título: 80% de concordância com a leitura humana (#145); com texto e revisor final seguem sem calibração (`data/roadmap.md`).

- **Disparo do envio:** o cron nativo do Actions (06:37 UTC) atrasa 4,5–10h (média 7h nas 40 execuções de out-nov/2026), então a edição não chega às 7h55. Solução mergeada (PR #59): disparo externo (cron-job.org → `workflow_dispatch`) às 7h55 BRT, com o cron nativo só como fallback e um job `guard` contra envio duplicado e contra segundo e-mail depois de um "transmissão parcial". **Setup feito em 16/11** (job no cron-job.org, 7h55 BRT; teste em dry run OK). **Validado em 18/11:** o disparo externo rodou às 7h55 BRT (ed. 241) e o cron nativo do mesmo dia foi pulado pelo `guard`. Detalhes e falhas em `ops/disparo-externo.md`. Token `aya-dispatch` vence em 15/11/2027: renovar até meados de out/2027. [2026-12-15] O cron nativo de 14/12 atrasou ~20h, passou da meia-noite UTC e mandou a ed. 268 às 23h33 BRT de 14/12 (a das 7h55 de 15/12 pulou). Correção: o guard conta o run de cron pelo dia agendado e o pipeline usa o número do guard (detalhe em `ops/disparo-externo.md`).
- **Modelo:** `deepseek-v4-flash`. Fonte da verdade: `llm_config.py`.
- **Editorial:** framework v5.5 (calibração de 17/11, PR #66) com ajustes v5.5.1 (RADAR, #67), v5.5.2 (papers com resumo no input, #68) e v5.5.3 (follow-up controlado no guard de repetição, #69), todos mergeados em 17/11; v5.5.3 em `prompts/curation_template.txt` desde a ed. 241 (18/11); resumo de 650 caracteres e guard do radar (#71, sem mudar prompt) desde a ed. 242 (19/11). **Input do LLM desde a ed. 243 (20/11):** summary do feed em todas as fontes, com herança no dedup (#76); `excerpt` (início do artigo) dos 10 primeiros itens do pre-filter (#79, `article_fetch.py`, liga/desliga em `sources_config.json` → `article_fetch`); warning `[META]` no `validate_tone` contra texto que comenta o input ("o título não diz…", #79). **Redundância entre camadas (21/11, ed. 245+):** Transmissão não reconta o achado, 1ª frase do corpo não reconta o título; guard `[REPEAT]` em `validate_tone` (detalhe em `data/fila-editorial.md`). **Assunto (23/11, ed. 247+):** `edition_headline` escrita pelo LLM encapsula a edição; o código valida e, se falhar, usa o título do achado (`[HEADLINE]` no log). O freeze de 17/11 foi quebrado em 19/11 por decisão da Isis (ed. 242 escrevia a partir do título); a contagem de 5 edições recomeçou na 243 e, com as mudanças de 21 e 23/11, recomeça na 247. [2026-12-09] Com as mudanças de prompt de 03/12 (#91) e 09/12 (#109), a contagem recomeça de novo na ed. 263 (10/12, primeira com o #109): 5 edições medidas = ed. 263 a 267 (até 14/12). Revisor final em modo `shadow` (`sources_config.json` → `final_review.mode`). **Achado do dia exige decisão (03/12, PR #91, ed. de 04/12+):** main_find precisa passar o TESTE DE DECISÃO com SIM; movimento de negócio sem efeito nomeado não é main_find. Entrou sem replay, por decisão da Isis; replay retroativo pendente (`data/fila-editorial.md`). **Diversidade por fonte na saída (23/11, PR #84, higiene sem mudar prompt):** máx. 2 itens por fonte na edição e 1 no radar; menos de 3 quick finds → sobem itens do radar (`[FONTE]`/`[PREENCHE]` no log; diagnóstico em `data/roadmap.md`).
- **Memória da chamada (19/12, prompt + código, PR #121, em produção desde a ed. de 20/12):** a chamada (assunto do e-mail) passa a ser guardada em `editions.jsonl` (`headline`); a curadoria vê as últimas 14 e o código descarta a que repete uma expressão delas (`[HEADLINE]` no log). Motivo: "a IA sai do chat" em 5 de 20 chamadas. [2026-12-21] A trava também barra a fórmula "IA/agentes + entra/sai/vira/chega" no começo da chamada (ed. 273 repetiu a 271 com outras palavras). Detalhe em `data/fila-editorial.md`; iniciativa "Pauta repetida" em `data/roadmap.md`.
- **Medição de relevância para PM (24/11, PR #85, tooling, não muda a edição):** `decision_labels.py` rotula cada item como P (decisão), T (técnico) ou C (contexto) e o Content Report ganha a seção 2b; linha de base humana de #234–#247 em `tests/fixtures/decision_labels_human.json`. A calibração roda sozinha em PR que muda o juiz (`judge-calibration.yml`); até calibrar com texto, use os números só como tendência. Os pesos das fontes de pesquisa foram antecipados em 01/12 (bullet abaixo); trava de código e campo de decisão obrigatório só depois de 3 a 5 edições medidas; ordem em `data/roadmap.md` e `data/fila-editorial.md`.
- **Peso das fontes de pesquisa (01/12, parâmetro, não muda o prompt):** `arxiv_ai` e `huggingface_papers` baixaram de 1,3 para 0,9 em `sources_config.json` (PR #88, mergeado em 01/12; valem desde a edição de 02/12). Medir pela seção 2b do Content Report; detalhe em `data/fila-editorial.md`.
- **Fontes de lançamento e peso dos blogs oficiais (03/12, parâmetro e fonte nova, não muda o prompt):** `anthropic_blog`, `openai_blog` e `github_blog` subiram de 0,8 para 1,2 (eram os menores pesos do sistema, abaixo de HN e TechCrunch). Quatro fontes novas de lançamento de produto: `claude_blog`, `google_ai_blog`, `figma_releases`, `notion_releases` (feeds validados em 01/12). Valem desde a edição seguinte ao merge. Medir pela seção 2b; detalhe em `data/fila-editorial.md`.
- **Fonte da Meta corrigida (06/12, fonte, não muda o prompt):** `meta_ai_blog` lia `research.facebook.com/feed`, parado desde mai/2023 e injetado no pool todo dia como se fosse novo; agora lê o Meta Newsroom (`about.fb.com/news/feed/`, `recency_hours` 72). Achado ao investigar por que o lançamento do Muse no Brasil (03/12) não entrou; o gap de imprensa tech BR está em `data/fila-editorial.md`.
- [21/12/2026] Painel V2 aprovado para entrega privada a cada disparo manual por padrão e no primeiro processamento agendado de sábado. Confirmar recebimento no roadmap.
- **Content Report no sábado (06/12):** `content-report.yml` passou de segunda 12:00 UTC para sábado 06:00 UTC, para o ciclo ler → decidir → mergear caber no fim de semana. Se o cron nativo atrasar, a revisão semanal agendada no Claude dispara o workflow manualmente.
- **Feedback de leitor da ed. 262 (09/12, ed. de 10/12+):** destaque promovido sem texto duplicado (#108, higiene), score e contagem de fontes fora do texto com guard `[SCORE]` (#109, prompt, **sem replay**) e callout renomeado para "O que muda pra você?" (#110, só display). Contam juntos no Content Report. Abertos (explicação no rodapé, macro-temas, "o que ficou de fora", personalização) em `data/roadmap.md`.
- **Marco agente (07/12):** primeiro passo é o deep dive autônomo depois da curadoria, com até 3 buscas por notícia, decidido por critério e não por regra, em `shadow` atrás de feature flag. **Passo 0 em produção (PR #95, 07/12):** `llm_usage.py` registra tokens e latência por chamada de LLM (`[USAGE]` no log, resumo em `memory/llm_usage.jsonl`). **API de busca:** Tavily, secret `TAVILY_API_KEY` configurado em 07/12. Ainda não há código do deep dive. [2026-12-19] A Isis pediu calma: sem prazo, só depois da calibração dos juízes. Detalhe e ordem em `data/roadmap.md`.
- **Fonte `tecnoblog` (14/12, fonte nova, não muda o prompt):** imprensa tech BR, só o feed do tema IA, `region: latam`, peso 0,9. Fecha o gap do Muse (03/12). Primeira fonte a seguir `ops/fontes.md` inteiro, incluindo o teste de encaixe por amostra (passo 1b). Medir pela distribuição por fonte do Content Report; detalhe em `data/fila-editorial.md`.
- **Fonte `camara_noticias` (25/12, fonte nova, não muda o prompt, PR #148):** Agência Câmara filtrada por termos de IA, para acompanhar projetos de lei (o marco legal da IA vota na Câmara em fev/2027). `region: latam`, peso 0,8. Senado avaliado e fora por ora. Detalhe em `data/fila-editorial.md`.
- **Janela de 48h para `anthropic_blog` e `openai_blog` (25/12, parâmetro, não muda o prompt, PR #153):** posts datados à meia-noite eram sempre cortados pela janela de 24h. Primeiro passo do mapa dos grandes players. Na mesma data, a trava de repetição (`memory_store.py`) passa a contar empresa e produto principal como um nome só. Os próximos passos estão em `data/roadmap.md` (Mix de fontes).
- **Fonte `model_watch` (26/12, fonte nova, não muda o prompt):** vigia de desligamentos e preços anunciados, lida das páginas oficiais da OpenAI, da Anthropic e do Google. Só gera item em dia de aviso novo ou a 30, 14 e 3 dias da data. Origem: mapa das fontes de 25/12, por tipo de informação. Detalhe em `data/fila-editorial.md`.
- **Leitura para post pessoal no LinkedIn (19/12):** segunda e quinta, a AYA envia por e-mail fato central, sinal de mudança, implicação para produto, tensão e perguntas contextualizadas; não escreve o post. Isis constrói a interpretação em sua própria voz e publica no perfil pessoal, apresentando a AYA como fonte de curadoria. O código seleciona as notícias (ranking P/T/C); conexões são opcionais e não devem ser forçadas. Respostas ao e-mail não são capturadas. O brief é enviado em e-mail multipart, com HTML responsivo e texto simples como fallback. Fonte para Claude: `CLAUDE.md`, `context/marca.md`, `data/estado-atual.md` e `data/roadmap.md`.
- **Coerência depois dos filtros (19/12, código, PR #125, em produção desde a ed. de 20/12):** se a Transmissão ou a chamada citam notícia que um filtro tirou depois da curadoria (achado trocado ou quick find removido), o código pede à IA uma versão nova das duas (`coherence.py`, log `Coerência`). Antes só a Transmissão era reescrita, e só na troca do achado. Detalhe em `data/fila-editorial.md`.
- **Seção LANÇAMENTOS (19/12, prompt + código + template, PRs #122 e #123, em produção desde a ed. de 20/12):** os blogs oficiais de produto (`sources_config.json` → `launches`) ganham uma seção própria antes do Radar, em vez de disputar o achado do dia; só viram achado se mudam uma decisão já tomada. Decisão da Isis no lugar de limitar essas fontes. Detalhe em `data/roadmap.md` (passo 2.7).
- **Fontes:** 30 habilitadas. Confira com `python scripts/source_stats.py`. [2026-12-07] Números alinhados no site, no about e em `data/`; `tests/test_docs_sync.py` agora trava todos eles. Para mexer em fonte, siga o checklist de `ops/fontes.md`, e use `scripts/check_feed.py` para saber se o feed está vivo.
- **Prioridade editorial:** plano de out/2026 — as 6 recomendações estão concluídas. Estado atual e próximos passos em `data/roadmap.md`.
- **Posicionamento decidido (15/11):** recorte para PMs dentro do Tech Operator, com critério "muda uma decisão de produto", linha "O que muda pra você?" (nome que o leitor vê desde 09/12, #110, aprovado de vez pela Isis em 14/12; o LLM segue escrevendo o marcador interno "→ No seu trabalho:", que o código usa para achar a linha) e pilar 5 (IA, consciência e cultura). Passo 1 (a linha) está em produção desde 15/11 e foi revisada em 17/11 (a medição reinicia); a leitura planejada para ~13/12 não foi fechada e hoje se mede o conjunto (`data/roadmap.md` → Recorte PM); o passo 2 (critério de curadoria, TESTE DE DECISÃO) entrou na calibração v5.5 de 17/11; o passo 3 (pilar 5) ainda não está no prompt. Ordem e medição em `context/produto.md`.
- **Migração de contexto em andamento:** Fase 2. `context/produto.md`, `context/marca.md`, `context/editorial.md` e `data/` (estado-atual, roadmap, fila editorial, métricas) já migrados; falta mover o resto de `docs/` pra `ops/`. Este mapa é atualizado a cada passo.

## Onde está a verdade

Quando o código e um doc discordarem, o código vence.

| Assunto | Fonte da verdade | Atenção |
| --- | --- | --- |
| Arquitetura, como rodar, CI | `README.md` | |
| Produto, público, métricas | `context/produto.md` | inclui a direção para PMs e as perguntas em aberto |
| Estado do pipeline | código (`llm_config.py`, `sources_config.json`); resumo em `data/estado-atual.md` | `docs/historico/CURRENT_STATE.md` é de maio, só histórico |
| Roadmap, status de cada iniciativa e histórico de entregas | `data/roadmap.md` | painel por estado no topo; junta `docs/historico/OLD-ROADMAP-ate-out-2026.md` + `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md` |
| Regras editoriais (runtime) | `prompts/` | só muda com dry run (ver regras); o porquê de cada regra está em `context/editorial.md` |
| Fila de ajustes editoriais | `data/fila-editorial.md` | |
| Onde medir cada métrica | `data/metricas.md` | separado em leitor/negócio, juiz de IA e operação; sem números reais |
| Histórico editorial e técnico | `docs/EDITORIAL_RETROSPECTIVE.md`, `docs/DOC_PROCESSO_DAILY_SCOUT.md`, `docs/SOURCES_STUDY.md`, `docs/historico/` | só leitura |
| Marca e visual | `context/marca.md` (resumo) → `~/Documents/isis-brain/10-projetos/newsletter-aya/brand-system/SYSTEM.md` (detalhe); arquivos em `brand-assets/` | a persona anime foi descartada |
| Vault sync | `scripts/README.md` | notícias vão para `07-sinais/` |
| Memória editorial | `memory/README.md` | |
| Qualidade | `reports/` (content report semanal), `debug/` (audit por edição) | |

**Ignore:** `.claude/worktrees/` (cópias antigas do repo), `blueprint/archive-internal/` (histórico de março e abril).

## Quando ler o quê

- **O que está rodando, publicado, em medição ou vem depois; próxima decisão:** `data/roadmap.md` → Painel.
- **Ajuste editorial** (o que entra, o que sai, tom): `data/fila-editorial.md` → `data/roadmap.md` → `context/editorial.md` (o porquê) → o prompt em `prompts/` (a execução).
- **Fonte nova, trocada, quebrada ou desligada:** `ops/fontes.md` (checklist) → `sources_config.json` + `sources/`.
- **Edição não saiu, saiu tarde ou saiu duplicada:** `ops/disparo-externo.md` (falhas, métricas, reenvio) + `README.md` (seção CI) + `.github/workflows/daily-scout.yml` + `debug/`.
- **Produto, público, posicionamento:** `context/produto.md`.
- **Marca, visual, persona:** `context/marca.md` → `SYSTEM.md` no vault pro detalhe.

## Regras de produção

- Mudança em `prompts/` ou no pipeline só com dry run (`python scripts/manual_dry_run.py`) e `pytest tests/` passando.
- Uma mudança editorial por vez, medida no Content Report seguinte.
- [2026-11-17] Mudança em `prompts/` só entra comparada com a base no replay (`scripts/prompt_replay.py`, ver `scripts/README.md`); uma única edição de teste não é evidência. [2026-12-09] O replay roda sozinho em PR que toca `prompts/` (`prompt-replay.yml`) e comenta o resultado no PR; não bloqueia o merge. Editorial congelado até 5 edições reais medidas (exceto bug ou parâmetro).
- Nunca exponha qual modelo de LLM a AYA usa em texto público (site, e-mail, social).
- O repo é público: nada de dados internos (IDs de planilha, métricas de assinantes, notas pessoais) em arquivos versionados.
- Push só quando a Isis pedir. Mudanças entram por PR, que ela aprova.

## Write-back

- Quando a Isis corrigir algo ou vocês tomarem uma decisão, atualize o arquivo certo e diga em 1 linha o que mudou:
  - correção de tom ou critério editorial → `data/fila-editorial.md`
  - decisão com alternativas (stack, marca, posicionamento) → ADR no vault (`04-decisoes/`) + 1 linha em "Estado em 1 minuto" se mudar o estado
  - algo quebrou e foi resolvido → seção de troubleshooting do doc da área (`README.md` ou `scripts/README.md`)
  - mudou estado, modelo, fontes ou prioridade → "Estado em 1 minuto" acima
  - mudou o andamento de uma iniciativa → `data/roadmap.md`
  - mudou o funcionamento do pipeline → `data/estado-atual.md`
- Antes de adicionar uma regra, procure uma parecida: edite, não duplique. Regras novas entram com data: `- [2026-11-15] ...`.
- Write-back nunca altera `prompts/` ou o pipeline: isso é mudança de produção e segue as regras acima.

## Manutenção

- Este arquivo tem no máximo 150 linhas. Passou disso, consolide antes de escrever.
- Se `last-reviewed` passar de 30 dias, avise a Isis no início da sessão.

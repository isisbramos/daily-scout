# Onde medir cada métrica

> last-reviewed: 2026-12-19 · Mapa de onde checar cada métrica, separado por finalidade. Sem números reais e sem ID de planilha: isso fica fora do repo, que é público. As metas de produto estão em `context/produto.md`; o estado de cada iniciativa que depende destas métricas está em `data/roadmap.md`.

As métricas da AYA medem três coisas diferentes. Não troque uma pela outra:

| Grupo | Pergunta que responde | Quem dá o número | Pode guiar decisão de produto? |
| --- | --- | --- | --- |
| **A. Leitor e negócio** | A AYA está entregando valor para quem lê? | Pessoas reais (abertura, clique, voto, inscrição) | Sim. É o resultado |
| **B. Qualidade editorial estimada** | O texto segue as regras editoriais? | Um juiz de IA lendo a edição | Só como sinal, e só depois de calibrado. **Não é feedback de leitor** |
| **C. Saúde operacional** | O pipeline rodou certo e no horário? | Logs e arquivos do próprio pipeline | Não diz nada sobre valor; diz se a edição saiu como deveria |

Coluna **"Verificável no repo?"**: ✅ dá para conferir com o que está commitado; 🔶 parte está no repo; ❓ **a confirmar** fora do repo (painel do Buttondown, planilha, secrets); ❌ **indisponível hoje**.

> **[2026-12-19] Confirmado pela Isis:** o plano free do Buttondown **não tem analytics**. Abertura, CTR, unsubscribe por edição, engaged subs, retenção e distribuição de cliques **não podem ser medidos hoje**. A única medida de clique disponível é a própria (clique por achado, aba `clicks`). Como medir leitor sem analytics é uma decisão em aberto (`data/roadmap.md` → Passo 2).

## A. Resultado para leitores e para o negócio

| Métrica (meta em `context/produto.md`) | Onde medir | Verificável no repo? | Como |
| --- | --- | --- | --- |
| CTR, ou taxa de clique (North Star A) | Buttondown (analytics) | ❌ plano free | Sem analytics no plano free. Proxy possível: cliques da aba `clicks` ÷ assinantes (não é a mesma coisa: só conta links dos achados). |
| Engaged subs (North Star B) | Buttondown (analytics) | ❌ plano free | Depende de abertura e clique por assinante. O gate de personalização (250 engaged subs) não é medível hoje. |
| Novos assinantes por semana (Growth) | Buttondown (lista de assinantes) | ❓ | A lista de assinantes não depende de analytics; a confirmar se o free mostra data de inscrição. |
| Open rate, ou taxa de abertura (Surface health) | Buttondown (analytics) | ❌ plano free | Sem analytics no plano free. A regra de cadência de `context/produto.md` (rever se < 30% por 3 semanas) não é aplicável hoje. |
| Unsubscribe por edição (Quality signal) | Buttondown (analytics) | ❌ plano free | Sem analytics no plano free; dá para ver só a lista de quem saiu, a confirmar. |
| Retenção de leitura em 30 dias (Retention) | Buttondown (analytics) | ❌ plano free | Sem analytics no plano free; sem instrumentação própria no repo. |
| % de assinantes que clicam ≥ 1 link por semana (Click distribution) | Buttondown (analytics) | ❌ plano free | A aba `clicks` não identifica assinante (de propósito), então também não serve de proxy. |
| Clique por achado (complemento, não é métrica-meta) | Aba `clicks` da planilha → `click_join.py` | 🔶 só a ordem | Camada 2, ligada desde 07/12/2026 (secret `TRACK_BASE_URL`; detalhe em `data/estado-atual.md`). O Content Report grava em `memory/editions.jsonl` só a ordem das notícias clicadas (`clicks_rank`, sem números, porque o repo é público); os totais saem no painel por e-mail. O script descarta robô declarado, rajada e repetição. **Caveat:** mistura cliques da Isis e de leitores, e um scanner que abre um link só ainda passa. |
| Feedback ratio, voto 🔥/👍/😐 (Editorial fit) | Planilha de feedback → `memory/editions.jsonl` → `reports/` | 🔶 | `feedback.html` grava na planilha (ID em `feedback_join.py` e `apps-script/Code.gs`, não repetido aqui). `feedback_join.py` junta em `memory/editions.jsonl` (campo `feedback_score`) e o Content Report agrega. **Origem do voto (item G, 22/12):** o voto feito em navegador marcado como editora sai das contas do relatório; como marcar em `docs/FEEDBACK_SETUP.md`. **Caveat:** votos anteriores à primeira marca aparecem como "sem identificação" e continuam nas contas; não suponha autoria pelo estilo. |
| Assinantes vindos do LinkedIn | Buttondown (UTM/referrer na inscrição) | ❓ | Planejado: `utm_source=linkedin` no link do post. A confirmar se o free guarda a origem da inscrição. |

**O que o repo não tem:** nenhuma coleta própria de abertura, CTR, inscrição, unsubscribe ou retenção. No Buttondown, essas métricas dependem de analytics, que o plano free não tem (confirmado em 19/12). O código só usa o Buttondown para enviar (`delivery.py`, API) e para ler o arquivo público de edições (`scripts/build_archive.py`, `social/digest.py`), não para ler analytics.

## B. Qualidade editorial estimada por um juiz de IA

Leitura de um LLM sobre o conteúdo. Serve para achar erro de execução e acompanhar tendência. **Nenhum destes números é opinião de leitor**, e só o P/T/C foi comparado com leitura humana, em 23/12 e só pelo título (`data/roadmap.md` → "Calibrar os instrumentos de avaliação").

| Métrica | Onde medir | Verificável no repo? | Caveat |
| --- | --- | --- | --- |
| Notas do audit por dimensão (Editorial, Tom, Diversidade, Intro, Reasoning) e overall | `debug/edition_N_audit.json` → seção 2 do Content Report | ✅ | **Régua mudou em 14/12** (v1 → v2, #119; campo `audit_version`). Notas Editorial e overall de v1 e v2 não são comparáveis. Em 19/12 a reauditoria rodou (ed. 245–265 na v2: 2,9), mas o passo da cobertura sobrescreveu as notas novas com as antigas e o relatório saiu misturando as duas réguas; corrigido no #129 (19/12). [21/12] Relatório rodado de novo: ed. 245–274 todas na v2 (overall 2,8), base comparável a partir daqui. Régua v2.1 (#135) só acrescenta a seção Lançamentos e re-audita da ed. 273 em diante. |
| False negatives e false positives por fonte | Audit → Content Report | ✅ | Na revisão de 07/12, o audit v1 puxava papers e HN como false negatives. O audit só julga o que entrou no pool (notícia ausente do pool não aparece). |
| % de itens em P, achado do dia em P, itens T por edição (relevância para PM) | `debug/edition_N_labels.json` (`decision_labels.py`) → seção 2b do Content Report | ✅ | Alvos de partida são **hipóteses**: ≥ 60% em P, achado do dia sempre P, no máximo 1 item T. Linha de base humana (#234–#247, 65 itens): 27 P, 20 T, 18 C; achado em P em 11 de 14 (`tests/fixtures/decision_labels_human.json`, uma avaliadora, só pelo título). Calibração de 23/12: 80% de concordância pelo título; o juiz é conservador (acha 16 dos 25 P humanos). O modo com texto, usado no relatório, ainda não foi calibrado: use para tendência, não como valor absoluto. Repete sozinha em PR que muda o juiz (`judge-calibration.yml`). |
| Veredito do revisor final | `debug/edition_N_review.json` → "Revisor final × audit" no Content Report | ✅ | Em `shadow`: não muda a edição. Aprovou 44 de 44 itens na revisão de 07/12. Promover para `enforce` só com concordância alta com o audit v2. |
| "Juiz × leitor" | Content Report | 🔶 | Cruza a nota do audit com o voto; amostra pequena. Desconta os votos da editora; os sem identificação ainda entram (grupo A). |

`debug/` guarda o audit por edição. Isso é qualidade editorial, não métrica de leitor, e não substitui nenhuma métrica do grupo A.

## C. Saúde operacional do pipeline

Diz se a edição saiu no horário e como o pipeline foi projetado. Alvo de quase todas: zero ocorrência ou dentro do limite.

| Métrica | Onde medir | Verificável no repo? | Alvo / leitura |
| --- | --- | --- | --- |
| Pontualidade do envio | Step summary do job `guard` em cada run; histórico com `gh run list` (`ops/disparo-externo.md` → Métricas) | 🔶 (Actions, não commitado) | Início em até 10 min depois de 7h55 BRT em 95% dos dias. Sustenta a promessa de `context/produto.md`. |
| Edição registrada / reenvio | `memory/editions.jsonl`, `memory/fallbacks.jsonl` (só existe depois do primeiro fallback) | ✅ | Uma linha por edição; "transmissão parcial" bloqueia segundo e-mail no dia. |
| `[META]` por edição | Log do run; depois, nota em `vault-outbox/` (regex `META_INPUT_PATTERNS` em `pipeline.py`) | 🔶 | Zero. Texto que comenta o input ("o título não diz…"). Base: 6 de 82 notas até a ed. 242. |
| `[INTRO]` por edição | Log do run | 🔶 | Zero depois do retry. Nome citado na Transmissão que não está em nenhum item. |
| Taxa de excerpt | Linha `Article excerpts: X/Y ok` no log | 🔶 | Abaixo de ~50%: revisar `SKIP_HOSTS` e o extractor em `article_fetch.py`. |
| `[HEADLINE]` | Log do run | 🔶 | Chamada descartada (tamanho, expressão repetida das 14 últimas). Desde a ed. de 20/12. |
| `[LANÇAMENTO]` | Log do run | 🔶 | Problemas da seção Lançamentos. Desde a ed. de 20/12. |
| `Coerência` | Log do run | 🔶 | Chamada e Transmissão reescritas porque citavam notícia que saiu. Desde a ed. de 20/12. |
| `[FONTE]` e `[PREENCHE]` | Log do run | 🔶 | Trava de 2 itens por fonte e reposição de quick finds (#84). |
| Tokens e latência por chamada de LLM | `[USAGE]` no log; resumo por edição em `memory/llm_usage.jsonl` | ✅ | Base para o teto de buscas do deep dive. Sem preço em dólar no código. |
| Cobertura: lançamentos da semana nos agregadores que não chegaram à curadoria | Seção 2c do Content Report (`coverage_check.py`, desde 19/12) | ✅ | Lista de candidatos por palavras do título, não veredito; conferir à mão. Não distingue "nunca entrou no pool" de "cortado no pré-filtro". |
| Fonte viva | `python scripts/check_feed.py`; distribuição por fonte no Content Report | ✅ | Fonte com 0 itens no pool por 2 semanas → checklist de `ops/fontes.md`. |

Logs do run ficam no GitHub Actions (não no repo). Os artifacts `debug-N` e `edition-N` expiram e não são commitados; o que o Content Report precisa ele baixa e commita em `debug/`.

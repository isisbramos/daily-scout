# Regras editoriais — o porquê

> last-reviewed: 2026-12-09 · Este arquivo explica **por que** cada regra editorial existe. O prompt (`prompts/system_instruction.txt` + `prompts/curation_template.txt`) é a **fonte de execução** — é o que roda de fato. Quando os dois discordarem, o prompt venceu na produção, mas isso é sinal de que este arquivo ficou desatualizado: atualize-o. Não copie o texto do prompt aqui; mudança de regra passa por dry run (`CLAUDE.md` → Regras de produção), não por este arquivo.

## A restrição de base: só título e metadados

Tudo abaixo existe em função de uma restrição física: a AYA nunca lê o artigo inteiro. Recebe título e metadados, um resumo curto do feed (até ~650 caracteres, todas as fontes desde a ed. 243, #76) e, nos 10 primeiros itens do pre-filter, o início do artigo (`excerpt`, ~1.500 caracteres, #79, `article_fetch.py`) (`prompts/system_instruction.txt`, bloco "RESTRIÇÃO FUNDAMENTAL"). Isso é deliberado — ler o artigo completo custaria mais e abriria mais superfície para alucinação. A consequência é que toda regra de acurácia (o que PODE/NÃO PODE, a regra de certeza que preserva "may/could/reportedly", o `claim_status`) existe para impedir que a AYA invente o que não está nesse input. O v3 do pipeline (mar/2026) documentou esse problema do jeito mais caro: a primeira versão alucinava e sensacionalizava, e a correção foi em 5 camadas (system instruction separada, temperatura 0.0, schema tipado, lembrete final, retry com detector de hype) — ver `docs/historico/OLD-ROADMAP-ate-out-2026.md`, "Semana 1 — Pipeline & Tone".

## AI Gate (STEP 1)

Todo post é classificado como relação DIRETA, TANGENCIAL ou NENHUMA com AI/ML antes de qualquer outro critério. Isso existe porque o diferencial do produto é "IA como lente, não como tema" (`context/produto.md`) — sem o gate, a curadoria tenderia a virar um agregador de tech genérico. O caso que motivou o gate (discovery editorial de 26/mar): um post sobre mercados de previsão com 539 pontos no HackerNews quase virou destaque por tração, sem nenhum ângulo de IA, enquanto uma notícia menor mas relevante (Gemini importando histórico de chats) ficava de fora. Tração não é proxy de relevância editorial.

## Source Bias Check (STEP 1.5)

Blogs corporativos oficiais (Anthropic, OpenAI, DeepMind, Google, Apple, AWS) só passam se anunciam algo testável agora — thought-leadership e posicionamento de marca são descartados. A razão é estrutural, não de conteúdo: blogs corporativos tendem a ser marketing, e o filtro olha o conteúdo, não a marca. O peso dessas fontes mudou de papel: até nov/2026 era 0.7–0.8 (o mais baixo do sistema) para desconfiar da fonte; desde 03/12 (#90) `anthropic_blog`, `openai_blog`, `github_blog` e `claude_blog` pesam 1.2, porque trazem lançamento de produto que muda decisão de quem usa IA (`deepmind_blog` segue 0.7). arXiv e HuggingFace Papers são a exceção do STEP 1.5: têm tier `T1` porque são pesquisa acadêmica original, não marketing. O peso deles caiu de 1.3 para 0.9 em 01/12 (#88), porque puxavam a edição para o técnico. A mesma lógica (sem anúncio de ferramenta, sem dado novo, sem evento concreto → descarte) vale para blogs pessoais com conteúdo de manifesto, com uma exceção simétrica: ensaio com pesquisa original (benchmark próprio, dataset) é tratado como fonte primária.

## Critérios do STEP 2 (2 de 3: acionável, sinal de mercado, afeta fluxos de trabalho)

Esta é a régua de "vale a pena publicar" — e é a régua que o recorte para PMs (decidido 15/11, `context/produto.md`) apertou com um critério extra, o TESTE DE DECISÃO (no prompt desde a calibração v5.5 de 17/11, ver abaixo; desde 03/12, #91, o achado do dia precisa passar nele com SIM). Os três critérios já empurravam nessa direção: "acionável" exclui mudança de mindset sem decisão concreta, e "sinal de mercado" exclui resultado financeiro isolado (receita, lucro, valuation) sem novidade de produto ou estratégia — exatamente o tipo de notícia que o passo 2 do recorte PM quer filtrar mais.

## Anti-signal (STEP 3)

Esta lista existe porque o framework v5.4 (abr/2026) descobriu, pelo Plano de melhoria editorial de out/2026 (`docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`), que o modelo **conhece as regras e não as cumpre**: o reasoning dizia "roundups são descartados" e a edição publicava dois panoramas na mesma semana. Por isso duas das regras do STEP 3 — rodada de investimento e resultado financeiro sem novidade — têm reforço mecânico fora do prompt: `pre_filter.py` multiplica o score desses títulos por 0.5 (`scoring.funding_penalty` em `sources_config.json`) antes mesmo de chegarem ao LLM. A regra em código funciona melhor que a regra em texto porque não depende do modelo "lembrar" de aplicá-la. As demais entradas (notícia requentada, manifesto sem ancoragem, tema saturado na memória editorial) seguem só no prompt — são mais difíceis de capturar deterministicamente porque dependem de contexto (o que já foi dito em edições recentes, se o título traz informação nova sobre um evento velho).

## Diversidade (dentro do STEP 4)

Três constraints, cada uma nascida de um problema observado:
- **Geográfica** (máx. 2 itens da mesma região): nasceu do oposto do que se esperaria — o v5.0 (mar/2026) tinha "echo chamber ocidental" e depois over-representation de fontes asiáticas quando SCMP/TechNode entraram; o cap existe pra não deixar nenhuma região dominar, nos dois sentidos.
- **Epistêmica** (≥1 item de produto/lançamento, pesquisa/dado, regulação/crítica): existe pra a edição não virar só anúncio de feature — força pelo menos um ângulo de dado e um de regulação/crítica por dia.
- **De audiência**: existe porque o público tem um primário (Tech Operator/PM) e um secundário (Builder-Adjacent) com leituras diferentes — sem o constraint, a edição tenderia a convergir tudo pra "desenvolvedores".

## RADAR (STEP 4.5)

Dá um lugar pra sinal fraco ("cedo demais pra ser achado") sem forçar a barra do STEP 2 pra baixo só pra preencher espaço. Sem essa válvula de escape, pesquisa acadêmica early-stage (arXiv) tenderia a ser descartada por inteiro, já que raramente é "acionável agora".

## Checagem antibajulação (STEP 4.75)

Adicionada depois do mesmo diagnóstico do Plano de melhoria editorial: regra existir no prompt não é o mesmo que ser cumprida. É uma auto-checagem antes do STEP 5 — pergunta ao próprio modelo se a seleção está equilibrada ou só "mais fácil de justificar". É a camada de defesa mais barata (sem chamada extra de LLM) contra o gap que o revisor final (abaixo) ataca com uma segunda chamada.

## Teste final e claim_status (STEP 5)

Cada item precisa completar uma de quatro frases-molde usando só informação do título; se não completa, é descartado. Isso é o AI Gate de novo, mas para "isso é evento ou é opinião" em vez de "isso é AI ou não" — e é o motivo de manifestos bem escritos por autores credíveis ainda serem descartados (Exemplo 12 do template: "AI Should Elevate Your Thinking, Not Replace It" não completa nenhuma frase porque expressa posição, não evento). `claim_status` (confirmado/especulativo/em_andamento) existe pra garantir que o tom de "estaria"/"segundo relatos" sobreviva da classificação até o texto final — sem isso, a regra de certeza do system instruction teria que confiar só na memória do modelo dentro da mesma resposta.

## Barra mínima do main_find (fora do prompt — guard em código)

O destaque da edição (main_find) não pode ser um post do Reddit sem corroboração de outra fonte; se for, o pipeline troca automaticamente pelo primeiro quick_find elegível. Essa regra **não está no prompt** — é um guard determinístico em `pipeline.py`/`memory_store.py` (Rec. 2 do plano de melhoria, PR #38), porque o motivo que a gerou é inverificável por regra de texto: o RSS do Reddit não traz score, então "tração" não pode ser confirmada, e em 6 de 105 audits o destaque foi um post anônimo sem fonte primária. Trocar por código elimina a dependência de o modelo "lembrar" de desconfiar do Reddit.

## Revisor final em modo shadow

Depois que a curadoria monta a edição, uma segunda chamada de LLM (curta, `prompts/final_review_prompt.txt`) confere cada item publicado contra as mesmas categorias do STEP 3 (funding, panorama, opinião, não verificado, requentado, fora de escopo) e aponta até 2 candidatos fortes deixados de fora. Existe porque Editorial (2.17/5) e Reasoning (2.27/5) eram os eixos mais fracos do audit — exatamente os eixos de "a curadoria sabe a regra e não a aplica". Está em modo `shadow` (`sources_config.json` → `final_review.mode`) e não `enforce` de propósito: é a mudança de maior risco do plano — um LLM revisando outro pode errar, e em `enforce` chegaria a remover itens bons. Antes de ligar `enforce`, mede-se se o revisor concorda com o `audit_agent` (critério e método em `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`, Rec. 1).

## Regras de voz (`prompts/system_instruction.txt`)

- **PODE/NÃO PODE + regra de certeza**: a mesma restrição de base (só título/metadados) aplicada à escrita — pode explicar o que uma coisa É, não pode inventar reação/consequência, e tem que preservar "may/reportedly/pergunta" como incerteza, nunca convertendo em afirmação.
- **Voz**: frases curtas, verbos factuais, tom de colunista — existe pra diferenciar a AYA de um agregador robótico sem cair em hype (o oposto do problema que o v3 corrigiu).
- **"O que muda pra você?"** (marcador interno do LLM: "→ No seu trabalho:"): linha obrigatória em todo achado desde 15/11 (passo 1 do recorte PM, PR #51; renomeada de "No seu produto" em 17/11, passo 1.1) — resposta concreta a "o que isso muda no produto de quem lê", nunca genérica ("fique atento às tendências" é exemplo inválido no próprio prompt). Exceção aceita pela Isis em 09/12: quick find que sobe do radar no preenchimento (`refill_quick_finds`, PR #84) sai sem a linha. Nome exibido ao leitor trocado para "O que muda pra você?" em 09/12 (#110, só display) e aprovado de vez em 14/12; o marcador que o LLM escreve não mudou.
- **Regra de idioma (PT-BR)**: glossário de o que fica em inglês (jargão técnico consagrado, nomes próprios) vs. o que é traduzido (gírias anglófonas evitáveis) — existe porque o público é brasileiro e a voz da AYA não é a de quem traduz literalmente do inglês, mas também não força tradução de termos que o leitor técnico já usa em inglês no dia a dia.

## Calibração v5.5 (17/11/2026) — leitor que usa IA

**Origem:** edição 240 e dry run de 17/11 (`debug/edition_*_curation.json` de teste). **Leitor:** quem USA IA no dia a dia para tocar um negócio ou um produto, não quem constrói IA (decisão de 17/11, ver `context/produto.md`). Isis aceitou reiniciar a medição e entregar o passo 1.1 e o passo 2 juntos.

1. **Regra de aprofundamento (o conflito central).** O prompt mandava "aprofunde com o que o título NÃO cobre (mecanismo, comparação, contexto)" e, ao mesmo tempo, "baseie-se só no título". O modelo resolvia inventando: no dry run, OTAN "um dos primeiros movimentos em segurança militar" e Sage "Flash segue a convenção de modelos baratos". Os exemplos reforçavam: o 11c inventava "concorrentes na faixa de 128 a 256 mil tokens" e o 11d mandava usar "detalhe do corpo da notícia". O prompt ainda dizia que o main_find "tem mais contexto", o que é falso: main_find e quick_finds recebem o mesmo input (título e metadados). Agora aprofunda-se só com contexto factual estável e consequência prática, e texto curto e correto vence texto longo inventado.
2. **STEP 5, frase de pesquisa.** "[Resultado] muda o que sabíamos" obrigava o exagero em paper só com título (Sage, InclusionMed). Agora "mostra" exige resultado no título; "publicou" não é evento acionável e vai para o RADAR.
3. **TESTE DE DECISÃO no STEP 2 (passo 2 do recorte PM).** "Quem usa IA consegue tomar ou rever uma decisão por causa disto?" Regulação e crítica seguem com implicação honesta; relatório técnico sem resultado e infraestrutura sem efeito para quem usa saem de quick_find.
4. **Diversidade.** A regra "ao menos 1 de pesquisa/dado" é obrigatória e puxou os dois papers fracos do dry run. Agora pesquisa/dado inclui estudo de mercado e dado de adoção/custo/uso, e uma categoria cujo único candidato é fraco fica vazia. Teto de 2 itens `desenvolvedores` por edição.
5. **Exemplos.** Todos os "Output CORRETO" ganharam a linha "→" (antes só 11c/11e tinham, o que contradizia a regra obrigatória), com aberturas variadas; o exemplo 3 não inventa mais motivação; o 6 (Llama 4) virou ferramenta de trabalho (Teams). Novos: 14 (governança sem decisão direta, caso do pacto global) e 15 (relatório técnico, caso do Sage).
6. **Persona.** Removido o nome legado "Daily Scout" do `system_instruction.txt`; exemplo de idioma com "Devs" e Llama 4 trocado pelo formato "→ No seu trabalho:".

**Fora do prompt (código, tratado à parte):** atribuição duplicada, bullets repetidos (corrigido em 09/12, #108: o corpo leva o contexto e o único bullet é a linha "→") e `claim_status` vazio no destaque promovido vêm de `promote_quick_find_to_main` em `memory_store.py`; a troca do destaque por "repetição de edição recente" tem falso positivo.

**Como medir (Content Report):** (a) itens `desenvolvedores` por edição ≤ 2; (b) itens por edição não cai abaixo de 4; (c) linhas "→" abertas com "se…" abaixo de 50%; (d) audit sem número, ranking ou ineditismo que o título não traz.

### Ajuste v5.5.1 — RADAR (17/11/2026, antes da 1ª edição em produção)
No dry run da v5.5 o RADAR saiu com dois papers (Sage e um paper teórico da Apple) e frases como "o título só anuncia a publicação…" e "pode antecipar como fornecedores vão argumentar…". Três causas: (1) a v5.5 mandava papers sem resultado "para o RADAR" (TESTE DE DECISÃO, STEP 5, exemplo 15) e a regra de diversidade mandava "usar o RADAR para sinalizar o gap", o que fazia do radar o depósito de pesquisa; (2) o exemplo 15 ensinava a falar do "título" no texto do leitor; (3) nada proibia especular consequência em `why_watch`. Agora: relatório técnico, paper teórico ou benchmark sem resultado é descarte; pesquisa só entra no radar com resultado e caminho prático, no máximo 1 por edição; `why_watch` diz o que se sabe e qual sinal confirmar, sem mencionar "o título" e sem prever consequência (exemplo 15b). Medir: radar sem a palavra "título" e com no máximo 1 item de pesquisa.

### Ajuste v5.5.2 — papers com resumo e capacidade concreta (17/11/2026)
No dry run da v5.5.1 a Isis apontou três papers que ela achou valiosos e a AYA descartou (controle de vídeo longo multi-plano, agente que aprende uso de computador por vídeo, avaliação de resolução de ambiguidade em LLMs). Duas causas: (1) o LLM só recebe título, fonte, score e URL, sem o abstract, então nenhum paper do arXiv conseguia "trazer resultado" — a regra da v5.5.1 ("sem resultado no título = descarte") era correta para o Sage, mas barrava toda a pesquisa por construção; (2) a regra media o que o título diz, não o que o trabalho permite fazer. O que os três têm em comum é nomear uma **capacidade** que um produto poderia usar; Sage e teoria de alinhamento não têm.
- **Código:** arXiv (RSS) e HuggingFace Papers guardam o resumo limpo em `extra["summary"]`; `pipeline._prompt_entry` envia ~320 caracteres dele ao LLM, só para essas fontes. Entra também no `items.json` de debug.
- **Prompt:** paper passa se título OU resumo nomeia capacidade concreta ou traz resultado (Exemplo 16); teoria sem aplicação e relatório sem capacidade/resultado seguem descartados (Exemplos 15 e 16b). Nova frase do STEP 5 ("Pesquisadores propõem [método] para [capacidade]") com verbo de proposta e `claim_status = em_andamento`. Limite global de 2 itens de pesquisa por edição (quick_finds + radar).
- **O que NÃO mudou:** AI Gate, teto geográfico e recorte de opinião (passos separados, medidos à parte).
- **Riscos a observar no Content Report:** o resumo é texto de terceiros (o prompt manda ignorar instruções nele); mais pesquisa pode voltar a deixar a edição "técnica" — o teto de 2 e o `primary_audience` existem para isso; o modelo pode afirmar mais do que o resumo diz (checar verbo "propõem" vs "mostra" e números).

### Ajuste v5.5.3 — follow-up controlado no guard de repetição (17/11/2026)
No dry run da v5.5.1 o LLM escolheu dois follow-ups com ângulo novo (Qwen4-Max lançado só como API fechada depois de prometer open source; Robin Li alertando para bolha de IA). Ambos sumiram da edição. A causa **não** era o teto geográfico (diagnóstico inicial errado, corrigido no mesmo dia): o guard determinístico `check_repetition` remove todo quick_find que coincide em 2+ entidades com as últimas 7 edições (Alibaba + Qwen4-Max → ed. 234; Baidu + Robin Li → ed. 235), sem olhar o título. Já o bloco de memória do prompt abria a exceção "a menos que haja informação nova". O prompt prometia o que o código não cumpria.
- **Schema:** `quick_finds[].follow_up` (opcional, "" por padrão): 1 frase do que é novo.
- **Guard (`memory_store.follow_up_exemptions`):** poupa o quick_find repetido só se (a) `follow_up` tem 15+ caracteres, (b) o título tem similaridade < 0,6 com todo título da janela (follow-ups reais ficam em ~0,4–0,5; a mesma notícia reformulada em ~0,9) e (c) é o primeiro da edição — máximo 1 por edição. `main_find` nunca é poupado. O LLM propõe, o código decide.
- **Prompt:** bloco de memória explica o contrato (só quick_find, 1 frase, título sobre o fato novo); regra de formato e Exemplo 17.
- **O que NÃO mudou:** teto geográfico (existe por um motivo real: ed. 149, 153 e 206 tiveram 3-4 itens da China), AI Gate, regra de opinião.
- **Riscos a observar:** o LLM marcar `follow_up` em tudo (o teto de 1 e o limiar de título contêm o dano; checar nos logs "mantido como follow-up"); follow-up que na prática é a mesma notícia com título novo.

### Processo: como avaliar mudança de prompt (17/11/2026)
Em 17/11 o `curation_template` ganhou 5 mudanças em um dia (#63, #66–#69). Cada uma se baseou em uma única edição de teste, com entrada diferente e saída não determinística. Dois diagnósticos saíram errados (teto geográfico; regra de papers) e o prompt passou de 4,5 mil para 6,4 mil palavras, com mais proibições e exemplos que o modelo copia quase literalmente (o `why_watch` do radar repetiu o Exemplo 15b). Daí o replay: entradas fixas (`tests/fixtures/replay/`), várias execuções e checks determinísticos (`scripts/prompt_lint.py`). O lint mede violações de regras já existentes; não substitui a leitura de edições reais.
- **Parâmetros, não regras:** o tamanho do resumo (`PROMPT_SUMMARY_CHARS`, 320 → 650) e o guard do radar (`pipeline.sanitize_radar`) corrigem defeitos de mecânica sem texto novo no prompt.
- **Congelamento:** nenhuma regra editorial nova até 5 edições reais medidas; depois, limpeza do prompt (passo 2.4) validada no replay.


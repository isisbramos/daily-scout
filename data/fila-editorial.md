# Fila de ajustes editoriais

**Registro de observações.** A ordem de implementação e publicação fica exclusivamente na [fila única do roadmap](roadmap.md#fila-única-de-mudanças-editoriais).

> Movido de `docs/EDITOR_NOTES.md` (migração de contexto, Fase 2). Mesmas instruções de uso de antes.

Espaço livre pra você (Isis, como leitora) anotar, assim que perceber, quando um
tema ou achado de uma edição não bateu com o que esperava da AYA. Sem formato
rígido — só data, edição (se souber o número) e o que não te convenceu. Escreva
aqui direto, ou me conte numa sessão do Claude Code e eu registro.

Isso vira a matéria-prima quando a gente senta pra revisar
[`prompts/system_instruction.txt`](../prompts/system_instruction.txt) (voz, regras
de acurácia, idioma) ou [`prompts/curation_template.txt`](../prompts/curation_template.txt)
(o que entra/sai, ranking, anti-signal) — mesmo processo de discovery que gerou
[`EDITORIAL_RETROSPECTIVE.md`](../docs/EDITORIAL_RETROSPECTIVE.md) na v4.

Depois de uma sessão de ajuste que resolve uma entrada, mova o resumo pra
`EDITORIAL_RETROSPECTIVE.md` como registro histórico do que mudou e por quê, e
apague a entrada daqui — este arquivo é só a fila de coisas ainda não tratadas.

---

## 2026-12-26 · Edição curta mesmo com itens no Radar

Isis confirmou a [aplicação do art. 10](../context/identidade/modelo-julgamento.md#edição-curta-com-radar). O número de vagas não justifica promover sinais. O item 6 da fila única deve alinhar a instrução de curadoria e o preenchimento automático sem modificar a regra de Lançamentos na mesma rodada.

## 2026-12-26 · Autonomia para destacar lançamentos

Isis decidiu permitir [promoção por valor excepcional](../context/identidade/modelo-julgamento.md#promoção-excepcional-de-um-lançamento). O teste deve distinguir uma novidade comum de um ganho que supera as demais pautas. Item 5 da fila única. Até a homologação, permanece a regra vigente de Lançamentos no prompt de curadoria.

## 2026-12-23 · Edição 276 · Impacto do Achado do Dia

**Em aberto.** No achado sobre OpenAI e Anthropic, Isis considerou genérico o salto da descoberta teórica para custos e escolha de fornecedor. Queria entender como a IA pode mudar o ritmo da pesquisa e quais possibilidades se abrem para outros problemas. Aplicações e ganhos comerciais precisam de evidências próprias.

**Escopo definido por Isis.** Começar apenas pelo Achado do Dia. Identificar a consequência mais relevante sustentada pelas fontes e distinguir efeito observado de possibilidade. Uma mudança de perspectiva pode ser suficiente mesmo sem ação imediata.

**Hipótese a testar.** O [teste de decisão](../prompts/curation_template.txt#L31) pode induzir uma utilidade profissional forçada. Verificar a evidência disponível na curadoria original antes de atribuir a causa. [Critério proposto](../context/identidade/avaliacao.md#impacto-do-achado-do-dia). Nenhuma alteração em produção.

## 2026-12-26 · Vigia de desligamentos e preços (fonte nova `model_watch`, não muda o prompt)

**Problema.** A AYA só lê lugares que publicam notícia, e muita mudança importante só altera uma tabela. O desligamento do GPT-5 e do o3 na API (11/12) não aparece em nenhum título das edições. GPT-4o e GPT-4.1 saem em 14/01/2027.

**Mudança.** A fonte confere todo dia as páginas oficiais de desligamento (OpenAI, Anthropic, Google) e a de preços do Google, que já traz os aumentos com data marcada. Vira candidato na seleção quando o aviso é novo (OpenAI e Anthropic publicam a data do aviso) ou faltam 30, 14 ou 3 dias. Modelos com a mesma data viram um item só. Não tem vaga garantida na edição.

**Por que não a tabela do LiteLLM, ideia inicial.** Conferida em 13 versões de 25/10 a 23/12: o fim do GPT-4o, avisado em 14/10, só entrou nela entre 10 e 18/11, e uma data do Google ficou errada por mais de uma semana.

**Encaixe (passo 1b).** Todo item é um desligamento ou uma mudança de preço com data, ou seja, muda uma decisão de quem usa aquele modelo. O risco é o alcance: parte dos modelos é pouco usada (ex.: voz, prévias).

**Não cobre.** Preço que muda sem aviso prévio (ex.: GPT-5.6 Sol, 02/12) e recurso de produto avisado só na central de ajuda (ex.: fim dos GPTs personalizados, 11/12).

**O que medir.** Quantos avisos viraram notícia; se algum modelo pouco usado tomou lugar de notícia melhor; WARNING `[model_watch]` no log, sinal de que uma página mudou de formato.

## 2026-12-25 · Trava de repetição confundia empresa com notícia (código, não muda o prompt)

**Problema.** A trava marca repetição quando duas notícias têm 2 nomes em comum. "Anthropic" e "Claude" já somavam 2, então qualquer notícia do Claude contava como repetida por até 7 edições. O mesmo com OpenAI/ChatGPT, Google/Gemini e Meta/Muse. Nas ed. 262 a 278, a trava barrou 24 itens; 12 deles só por empresa + produto, todos de outro assunto (ex.: ed. 277, senhas salvas no Claude, barrada por causa da restrição de pesquisa da ed. 273, e era o achado do dia).

**Mudança.** Empresa e produto principal contam como um nome só (`_FLAGSHIP_OF` em `memory_store.py`; inclui Microsoft/Copilot). Se for tudo o que as duas têm em comum, o título decide: muito parecido, ou com 2 palavras próprias em comum, segue barrada. Um terceiro nome em comum barra como antes.

**Conferência.** Regra nova sobre os 24 itens: 11 passam, 13 seguem barrados (entre eles as 4 repetições reais do ASTRA-bench). Limite: o log guarda só o começo do título e os nomes em comum.

**Fora desta mudança.** OpenAI/Codex (ed. 278) e Meta/WhatsApp (ed. 264) têm o mesmo sintoma, mas não são o produto principal. Decidir depois de medir.

**O que medir.** Linhas `[REPETIÇÃO]` no log; se alguma notícia repetida passou; e se Anthropic e Google ficam frequentes demais na edição. Entra no mesmo período da janela de 48h: ler as duas juntas.

## 2026-12-25 · Janela de 48h para Anthropic e OpenAI (parâmetro, não muda o prompt)

**Problema.** No mapa dos grandes players, `anthropic_blog` teve 0 itens na seleção em 17 edições (262 a 278), e o lançamento do Claude Opus 5.6 (21/12) não saiu em nenhuma. O feed data todo post à 00:00 UTC. O post sai à tarde e, no envio seguinte (10:55 UTC), já conta cerca de 35 horas: a janela de 24h o corta sempre. No `openai_blog`, parte dos posts tem a mesma data de meia-noite (ex.: ChatGPT for Marketing, 18/12).

**Mudança.** `recency_hours` 48 nas duas fontes. Decisão da Isis em 25/12: esta correção primeiro; feed do Gemini e blog do Microsoft 365 depois, um de cada vez.

**O que medir.** `anthropic_blog` deve aparecer em `Source distribution` no log em dias seguintes a um post. No Content Report, usos das duas fontes e, na seção 2c, lançamentos delas que ficaram fora. Vigiar repetição: post da OpenAI com hora real pode ser visto em duas edições seguidas (a trava de repetição cobre).

<!--
## 2026-12-21 — ed. 273: chamada com a mesma fórmula da 271
Tema/achado: "A IA entra na auditoria, no código e na pesquisa — e cobra regras" (273) repete a fórmula de "A IA sai do chat e entra no atendimento, no código e no contrato" (271) e o fim de "começam a cobrar regras" (259). A memória da chamada (#121) estava ativa e deixou passar.
Por que não bateu: a trava compara pares de palavras iguais; a IA troca as palavras e mantém a fórmula. "IA/agentes + entra/sai/vira/chega" aparece em 9 das 26 chamadas da 249 à 274. E "cobra" e "cobrar" contavam como palavras diferentes.
Critério novo (código, sem mudar prompt): a chamada que ABRE com IA/agentes/ferramentas e traz entra/sai/vira/chega nas 3 palavras seguintes conta como expressão repetida se outra das 14 últimas fez o mesmo; infinitivo e plural do verbo viram a mesma palavra. Histórico 155–274: pega 253, 256, 259 e 273 a mais, sem alarme falso ("Confiança no fornecedor de IA vira…" passa, porque quem vira é a confiança). Linha no prompt contra a fórmula fica para depois do freeze, com replay, se o fallback para o título do achado aparecer demais.

## 2026-12-19 — chamada e Transmissão falando de notícia que saiu da edição
Tema/achado: no dry run de 19/12, a trava de repetição trocou o achado (GPT-6.3 e criptografia → PhotoPeel da Apple), a Transmissão foi reescrita, mas a chamada continuou falando de criptografia. Só não saiu errada porque a memória da chamada a barrou por outro motivo. O audit já tinha apontado Transmissão citando quick find removido (ed. 246, 252, 253).
Por que não bateu: a IA escreve achados, Transmissão e chamada de uma vez; os filtros vêm depois. `coherence.py` (Rec. 6) só reescrevia a Transmissão, e só quando o achado do dia era trocado.
Critério novo (código, sem mudar o prompt da curadoria): depois de todos os filtros, o código compara a Transmissão e a chamada com o que saiu da edição (achado trocado ou quick find removido). Se alguma cita o que saiu, uma chamada curta à IA reescreve as duas (`prompts/intro_rewrite_prompt.txt`), com as mesmas travas da chamada (memória das 14 últimas). Se falhar: Transmissão no fallback de sempre; a chamada antiga só fica se não cita o que saiu, senão o assunto vira o título do achado. Log: `Coerência (motivo, método)`.

## AAAA-MM-DD — edição #NNN
Tema/achado: o que foi selecionado que não deveria, ou o que ficou de fora e deveria ter entrado
Por que não bateu: sua intuição, mesmo que ainda não esteja articulada como critério
Critério novo (preenchido durante a sessão de ajuste, não precisa vir pronto): —
-->

## 2026-12-19 — edições #270 e #271 (pauta e chamada parecidas)
Tema/achado: a Isis achou a 270 (Figma no Slack) e a 271 (Claude para empresas) parecidas, nas chamadas e nos achados: "agentes dentro dos softwares". Não era a mesma notícia; era o mesmo ângulo. 5 das 20 chamadas de 253 a 272 usam "sai/saem do chat" (253, 263, 264, 268, 271); a 261 repetiu "vira decisão de custo" da 254.
Por que não bateu: (1) a chamada (`edition_headline`) não era guardada; a curadoria não via as anteriores e nenhuma trava as comparava. (2) Os blogs oficiais (peso 1,2 e fontes de lançamento desde 03/12) passaram de 8% para 33% dos achados, e quase tudo deles é "agente novo no produto X". (3) A saturação de temas (`_theme_saturation`) conta por texto exato e não junta "agentes de trabalho", "agentes e ferramentas" etc.; mas agrupar por família foi descartado: "agentes" ficaria saturado em 15 de 16 edições, e agentes já aparecia em 13 de 17 edições antes de dezembro (é o assunto do mercado, não a repetição).
Critério novo: decisão da Isis em 19/12, duas mudanças em PRs separados, nesta ordem. **(1) Memória da chamada:** `editions.jsonl` guarda `headline`; o bloco de memória lista as últimas 14 chamadas; regra (6) do `edition_headline` no prompt; o código descarta a chamada que repete duas palavras de conteúdo seguidas de uma delas (`[HEADLINE] … repete`) e usa o título do achado. Nas edições 180–272, a trava pegaria só 261, 263, 264, 268 e 271. **(2) Seção de Lançamentos antes do Radar** (no lugar de limitar os blogs oficiais): PR seguinte. Medir: `[HEADLINE]` por edição no log e a fatia de achados dos blogs oficiais no Content Report.

## 2026-12-09 — rótulo do callout: "No seu trabalho" → "O que muda pra você?"
Tema/achado: o mesmo leitor da #262 achou que o nome do box não era o melhor e sugeriu "O que isso muda pra você?" ou "Tá, mas e aí??". Os leitores das ed. 257 e 260 tinham elogiado o conteúdo da linha, não o nome.
Critério novo: só o rótulo exibido no e-mail muda (`pipeline.CALLOUT_LABEL`), e o site acompanha. O LLM continua escrevendo o marcador "→ No seu trabalho:", que o código usa para achar a linha (callout, dedup do #107/#108, `build_archive.py`); `prompts/` não muda. Decisão da Isis em 09/12, antes do fim da medição do passo 1 (~13/12) e no mesmo dia do #109: na leitura do Content Report, as duas mudanças entram juntas a partir da ed. de 10/12. **[2026-12-14] Aprovado de vez pela Isis:** o nome é "O que muda pra você?". Trocar também o marcador interno seria mudança de prompt (replay); não foi pedido.

## 2026-12-09 — edição #262 (score e contagem de fontes no texto)
Tema/achado: o achado do dia dizia que o anúncio "apareceu em três fontes ao mesmo tempo" e "somou 1.085 pontos" no HackerNews. Leitor de fora (Tech Operator, head de TI) pediu informação mais direta; a Isis também se incomodava. Score ou contagem de fontes aparece em 31 das 95 notas de achado do `vault-outbox`.
Por que não bateu: é sinal interno de seleção, não informação para quem decide. Vinha de uma regra explícita do STEP 4 ("ao escrever, mencione: notícia reportada tanto no X quanto no Y") e dos Exemplos 3 e 9.
Critério novo: score, pontos, comentários e número de fontes ficam só na seleção, nunca no texto. Prompt (STEP 4 e Exemplos 3 e 9) + guard `[SCORE]` em `validate_tone` (1 retry, como o `[REPEAT]`) + métrica `score_no_texto` no `prompt_lint`. Pedido da Isis em 09/12. Ordem em relação ao C (Transmissão) e ao freeze: decisão dela no merge. Medir: `[SCORE]` por edição no log (meta zero) e `score_no_texto` no replay.

## 2026-12-07 — revisão de feedback das ed. 245–260 (leitor + LLM-as-a-judge)
Tema/achado: primeira revisão depois do PR #81 (repetição entre camadas). 5 votos em 16 edições; dois de leitores de fora, com comentário. (1) Ed. 257: a Transmissão abriu com perguntas (quem decide o que um modelo pode fazer, quem audita um agente) que a edição só tocou de leve; o leitor leu a abertura como pauta e cobrou a pauta. (2) Ed. 260: o achado do dia era um guia e o texto não citava o nome da peça; foi difícil reconhecer o link. Os dois elogiaram a seleção e a linha "→ No seu trabalho:". Da Isis: "muito técnico" (254).
Por que não bateu: (1) depois do #81 a Transmissão dá o recorte do dia, e o recorte pode prometer mais que os itens; o audit achou o mesmo em 246, 252 e 253 (intro cita item que não está na edição). (2) o título da AYA parafraseia e nada mostra o título original. Do lado do judge: o audit marcou 18 de 44 itens como false positive (17 em quick finds), mas os false negatives que ele sugere puxam para papers e HN, contra o recorte PM; o revisor final aprovou 44 de 44. Correção: o "297 posts" da 252 que o audit chamou de inventado é o `raw_count` real; o audit só vê os itens pré-filtrados.
Critério novo: **C** guard `[INTRO]` em código (nome próprio citado na Transmissão precisa estar num item publicado; 1 retry) e **E** título original da peça na linha do link (template), ambos sem mexer em `prompts/`. Depois, sem pressa: **A** realinhar o `audit_agent.py` ao TESTE DE DECISÃO, **G** separar o voto da Isis do voto de leitor. Próxima mudança editorial candidata, depois do replay retroativo do #91: **D** quick finds com a mesma régua do achado do dia; se o C não bastar para (1), entra junto a regra "a Transmissão só nomeia tema que tenha item publicado". Medir: `[INTRO]` por edição, nota Intro (régua do #98) e o próximo comentário de leitor.

## 2026-12-07 — régua da intro no audit (medição, não muda a edição)
Tema/achado: a Dimensão 4 do `audit_agent.py` perguntava se a 1ª frase da Transmissão mencionava o tema do main_find, e não checava recontagem. Desde 21/11 os prompts pedem o contrário: dar o recorte do dia sem recontar o achado.
Por que não bateu: a medição podia premiar a repetição que o prompt tenta evitar.
Critério novo: a Dimensão 4 penaliza intro que reconta o título ou é genérica. Notas de Intro (e o overall) de audits anteriores não são comparáveis com as novas; o `--skip-existing` não reavalia as antigas.

## 2026-12-06 — edições #256 a #259 (cobertura: lançamento de big tech no Brasil)
Tema/achado: o Muse, agente pessoal da Meta, foi lançado no Brasil em 03/12 (app, web e WhatsApp, com parceiros brasileiros) e nenhuma edição citou. Não foi descarte da curadoria: a notícia nunca entrou no pool. As duas fontes BR não cobrem produto (Agência Brasil passa por keyword filter no título; MIT TR Brasil não publicou), o HN não teve post sobre o lançamento brasileiro e a fonte da Meta estava morta (corrigida em 06/12, ver "Estado em 1 minuto").
Por que não bateu: `context/produto.md` promete perspectiva fora do eixo US/EU, mas notícia brasileira só chega se virar post no HN. Lançamento local de big tech muda decisão de PM brasileiro.
Critério novo (próximo passo, um por vez, depois de medir a correção da Meta): fonte de imprensa tech BR. Candidata `tecnoblog` (`https://tecnoblog.net/feed/`, testado em 06/12, já trazia o Muse) com `region: latam`; checar antes se o cap geográfico comporta 3 fontes latam.
**[2026-12-14] Entrou (PR `feat(fontes): tecnoblog`).** Pelo teste de encaixe (`ops/fontes.md`, passo 1b), o feed geral reprovou: 1 de 8 itens era IA, o resto era oferta, tutorial e telecom. O feed do tema IA (`tecnoblog.net/tema/inteligencia-artificial/feed/`) passou: 3 a 4 de 8 itens na zona AYA (Gemini Minis, Nano Banana 3, usos de IA mais buscados no Brasil; Duolingo processado por causa de IA no limite), contra a barra de 20%. Cap geográfico: 30% de 40 = 12 itens por região; latam soma no máximo uns 5 a 8 por dia, cabe. Medir: itens de `tecnoblog` no pool e na edição (Content Report, distribuição por fonte) e se o próximo lançamento de big tech no Brasil chega ao pool. Zero por 2 semanas → voltar ao passo 2.

**[2026-12-25] Fonte `camara_noticias` (Agência Câmara), PR #148.** Lacuna (passo 1): nenhuma fonte acompanha projeto de lei; pedido da Isis em 21/12 para ver o que muda ou pode mudar o uso de IA. O marco legal da IA (PL 2338/2023) está na Câmara, votação adiada para fev/2027. **Encaixe (1b):** 2.490 notícias de jul–dez/2026 do site, filtradas por termos de IA → 32 (cerca de 1 por semana). Das 30 mais recentes, 11 na zona AYA (37%: votação do PL 2338, PL que proíbe trocar professor por IA, regra de uso de dados por IA, comandos ocultos para manipular IA em processo judicial, patentes com IA, Marco da Economia Digital); conta conservadora 6 de 27 (22%), juntando as 4 da votação e tirando casos duvidosos. Fora: audiência e debate sem efeito. "Big techs", "plataformas digitais" e "dados pessoais" saíram do filtro: traziam imposto e moderação. Lê 2 feeds (tema Ciência e Tecnologia + últimas), porque o tema sozinho perde PL de outras áreas. **Senado ficou fora:** o feed (`www12.senado.leg.br/noticias/rss`) guarda só 15 itens (~7h) e não tem feed por tema; caminho futuro é a API de dados abertos. Medir: itens de `camara_noticias` no pool e na edição (distribuição por fonte do Content Report). Zero por 2 semanas fora do recesso (que vai até fev) → voltar ao passo 2.

## 2026-12-03 — edição #256 (relevância: notícia de negócio no lugar de lançamento)
Tema/achado: o achado do dia foi a Manifest comprando um escritório de advocacia; os quick finds trouxeram Xiaomi (modelo de robótica), ByteDance (agentes com teste de 14 dias) e OpenAI/Cursor/SpaceX. Notícia de negócio ou de modelo, não algo que mude uma decisão de produto de quem usa IA para construir. Um lançamento de ferramenta (Claude no Apple Watch, visto no LinkedIn) ficou de fora; não achei lançamento oficial da Anthropic, então pode ser app de terceiros.
Por que não bateu: (1) os blogs oficiais das ferramentas tinham os menores pesos do sistema (0,8), abaixo de HN (1,2) e TechCrunch (1,1); no pool de 03/12, `openai_blog` entrou com 2 de 8 itens recentes, e ficaram de fora "Bringing dots to more people in ChatGPT" e a parceria OpenAI e Salesforce; (2) nenhuma fonte cobre release notes (o `anthropic_blog` só traz notícia corporativa); (3) o TESTE DE DECISÃO deixa uma aquisição ser o achado do dia.
Critério novo: **(1) e (2) em parâmetro e fonte, sem mexer no prompt.** Pesos de `anthropic_blog`, `openai_blog` e `github_blog` de 0,8 para 1,2; fontes novas `claude_blog` (1,2), `google_ai_blog` (1,0), `figma_releases` e `notion_releases` (0,9). Dry run do pool com os mesmos itens: 10 entram e 10 saem; saem 6 itens de papers e technode (inclusive o da Xiaomi), entram Claude Managed Agents for Bedrock, Notion Notetaker e "How agents are reshaping software engineering". Risco conhecido: o feed do Figma mistura itens sem IA. **(3)** vai em PR separado (prompt, exige replay). Descartados: GitHub Changelog (ruído de API), Cursor (changelog parado desde 06/11), Linear, Gemini e ChatGPT release notes (sem feed).

## 2026-12-03 — achado do dia passa a exigir decisão (prompt, PR separado do de fontes)
Tema/achado: o achado do dia da #256 foi a Manifest comprando um escritório de advocacia. A regra do STEP 4 diz "item mais acionável OU com maior sinal de mercado", e o critério 2 do STEP 2 conta "aliança/aquisição" como sinal de mercado; o TESTE DE DECISÃO não dizia o que fazer com um NÃO de negócio.
Critério novo: **2 linhas no `prompts/curation_template.txt`.** (1) No TESTE DE DECISÃO: movimento de negócio (aquisição, fusão, parceria, acordo, contratação, rodada) sem efeito nomeado para quem usa NÃO pode ser main_find; só vira quick_find se título ou summary nomeia o efeito, senão descarte. (2) No STEP 4: main_find DEVE passar o TESTE com SIM, e entre os que passam, prefere-se lançamento numa ferramenta que o leitor já usa. **Não passou por replay** (precisa de `DEEPSEEK_API_KEY`); PR aberto como rascunho. Quebra o congelamento de 17/11 por decisão da Isis (03/12); a contagem de 5 edições recomeça na primeira edição com o prompt novo. Medir: lede P em quantas das próximas edições (linha de base: 11 de 14).

## 2026-12-01 — peso das fontes de pesquisa (parâmetro)
Tema/achado: as edições seguem técnicas demais (linha de base de 24/11: 42% P, 31% T, 28% C).
Por que não bateu: `arxiv_ai` e `huggingface_papers` tinham o maior peso do sistema (1,3) e puxavam papers para o topo do ranking.
Critério novo: **peso de `arxiv_ai` e `huggingface_papers` de 1,3 para 0,9** (parâmetro em `sources_config.json`, sem mexer no prompt). Dry run do pool com os mesmos 312 itens: pesquisa de arXiv e HF no pool de 40 vai de 8 para 5, o top 10 deixa de ter paper, 7 itens saem e 7 entram. O piso de 3 itens de pesquisa (`_ensure_epistemic_diversity`) continua. Efeito esperado: pequeno; alcança no máximo os itens de pesquisa. Medir pelo % P e pelo T por edição na seção 2b do Content Report, 3 a 5 edições. **Ainda aberto:** trava de código de dev/pesquisa na saída, campo de decisão obrigatório (passo 2.4).

## 2026-11-24 — edições #234 a #247 (relevância para PM)
Tema/achado: a edição segue técnica demais. Nos 65 itens de #234 a #247 (achado do dia + quick finds), 27 (42%) passam no teste "muda uma decisão de produto", 20 (31%) são técnicos e 18 (28%) são contexto sem decisão. O achado do dia foi P em 11 de 14 edições; a #246 teve 0 de 5.
Por que não bateu: o recorte PM está no prompt (TESTE DE DECISÃO), mas nada o mede. O audit usa critério genérico e o Content Report de 23/11 recomenda mais recall de arXiv e HackerNews (P1), o oposto do que se quer.
Critério novo: **medição, sem mudar a edição.** `decision_labels.py` rotula cada item como P (decisão), T (técnico) ou C (contexto); o Content Report ganha a seção 2b. Peso das fontes, trava em código e campo de decisão obrigatório ficam para depois da linha de base (ordem em `data/roadmap.md`). **Ainda aberto:** peso de `arxiv_ai` e `huggingface_papers` (1,3, o maior); cota de 3 itens de pesquisa em `_ensure_epistemic_diversity`; limites de pesquisa e de `desenvolvedores` só no prompt. Medir: % de P (alvo de partida ≥ 60%, hipótese), achado do dia em P, itens T por edição (≤ 1). Antes de confiar nos números, calibrar o juiz contra a leitura humana (`python decision_labels.py --calibrate`; fixture `tests/fixtures/decision_labels_human.json`, uma avaliadora, só pelo título). Recomendação: não agir no P1 do relatório de 23/11 até o audit ser alinhado a esse teste.

## 2026-11-23 — edições #244 e #246 (concentração por fonte) — correção de higiene
Tema/achado: a #246 saiu com 3 itens do TechNode (achado, quick find e radar); a #244 saiu com 2 quick finds porque o guard de repetição promoveu um deles a achado. No dry run de 15/11, a Apple ocupou 3 de 5 itens. O `max_per_source_pct` só limita a entrada do LLM.
Por que não bateu: a edição perde variedade de fonte e fica abaixo do mínimo de 3 quick finds sem que nada reponha.
Critério novo: **correção de higiene, 23/11/2026, PR #84, no código (sem mudar `prompts/`)** — no máximo 2 itens por fonte na edição e 1 por fonte no radar (prioridade achado > quick finds > radar); quando a edição fica com menos de 3 quick finds, itens do radar sobem para quick find (o `why_watch` vira o texto, sem linha "→ No seu trabalho:"). [2026-12-09] Decisão da Isis: essa exceção é aceita — o quick find que sobe do radar pode sair sem a linha (e sem o callout "O que muda pra você?"); não é bug a corrigir. **Para o Content Report:** esta correção é separada do passo 1.1 (PR #51/#63, linha "→ No seu trabalho:", em medição até ~13/12); conte como higiene, não como mudança editorial. Medir: `[FONTE]` e `[PREENCHE]` no log do Actions; edições com mais de 2 itens da mesma fonte (base 16–23/11: 1 de 8) e com menos de 3 quick finds (base: 1 de 8).

## 2026-11-23 — edições #245 e #246
Tema/achado: o assunto virou lista de nomes ("Signal, OpenRouter, TechCrunch e Inkling-2-Mini"; "MiniMax, Clover-35B-A3B-Preview, NoPeBench e Ant Group"). Não diz o que a edição traz e, na 245, incluiu a fonte (TechCrunch) como se fosse protagonista.
Por que não bateu: o assunto tem que encapsular o conteúdo do dia, não enumerar entidades.
Critério novo: `edition_headline`, escrita pelo LLM por último: até 70 caracteres com o fio entre os achados, do ponto de vista de quem decide produto; não repete o título do achado, não lista nomes, não cita fonte. O código valida (tamanho, repetição do título, vírgulas, fonte) e, se falhar, o assunto usa o título do achado. [2026-12-09] Decisão da Isis: o código também limita a 70 caracteres (antes aceitava até 90). Se o destaque for trocado e a headline falar do antigo, ela é descartada. Medir: % de edições com `[HEADLINE]` (fallback) no log do Actions. Os ledes da 245 e 246 já não recontam o título (mudança de 21/11 funcionando).

## 2026-11-21 — edição #244
Tema/achado: o mesmo fato aparecia 5 vezes antes do corpo: assunto do e-mail, título no topo (Buttondown), Transmissão, título do achado e 1ª frase do corpo ("METR atualiza gráfico de horizonte de tempo…" em todas). Nas 240 edições arquivadas, 168 (70%) abrem o corpo recontando o título.
Por que não bateu: cada camada tinha o mesmo trabalho (anunciar o fato). Leitura repetitiva.
Critério novo: uma camada, um trabalho. Assunto = protagonistas da edição; Transmissão = recorte do dia, sem recontar o achado; título do achado = o fato (único lugar); 1ª frase do corpo = contexto que o título não dá. Aplicado em 21/11 (PR "redundância entre camadas"), quebrando o freeze por decisão da Isis. Guard `[REPEAT]` em `validate_tone` (1 retry no máximo). Medir: % de edições com `[REPEAT]` no log e % de excerpts do arquivo que recontam o título (base: 70%).

## 2026-11-19 — edição #242
Tema/achado: o achado do dia (Gemini 4 Neon) falava do título em vez do lançamento: "nenhum desses pontos está no título", "o título não detalha preço". O mesmo padrão aparece em 6 de 82 notas do `vault-outbox` (Gemini 4 Carbon, FTC, China, GPT-6.2, OpenAI).
Por que não bateu: o leitor não vê o input. E a causa era o input: fora de arXiv e HF Papers, o LLM recebia só o título.
Critério novo: "não falar do input para o leitor (título, post, summary); se falta um dado que muda a decisão, dizer o que conferir no anúncio oficial". Tratado em #76 (summary em todas as fontes), #79 (excerpt dos 10 primeiros itens + regra no prompt + check `[META]`). **Em medição desde a ed. 243:** contagem de `[META]` por edição (meta zero) e taxa de excerpt. Mover para `EDITORIAL_RETROSPECTIVE.md` depois de 5 edições.

## 2026-11-17 — edição #240
Tema/achado: o item do pacto global (COP31) saiu com uma linha "No seu produto" que falava de operação no Brasil exigindo transparência energética — contexto que o título não traz. Em geral, a edição soa técnica demais (papers, chips, modelos de fronteira).
Por que não bateu: a AYA é para quem constrói COM IA e usa IA no dia a dia para ajudar o negócio, não para quem constrói IA.
Critério novo: tratado no passo 1.1 (PR da branch `feat/linha-no-seu-trabalho`): linha vira "→ No seu trabalho:" e o prompt proíbe inventar contexto. **Ainda aberto:** o passo 2 (critério de curadoria no STEP 2) deve usar a mesma redação de leitor ("quem usa IA no trabalho"), e vale checar o peso das fontes (arxiv_ai e huggingface_papers têm o maior weight, 1.3).

## 2026-11-17 — edição de teste (dry run da v5.5.1)
Tema/achado: ficaram de fora três papers que a Isis achou interessantes (controle de vídeo longo multi-plano, agente de uso de computador, resolução de ambiguidade em LLMs), além de itens de IA no seguro (MIT Tech Review Brasil), "We don't need more apps. We need better open source" (HN) e Uber/Zipline.
Por que não bateu: a v5.5.1 descartava paper sem resultado no título, e o LLM nunca via o abstract.
Critério novo: tratado no passo 2.1 (v5.5.2): resumo no input + regra por capacidade concreta. **Ainda aberto (um por vez):** teto geográfico derrubou o Qwen4-Max; AI Gate corta tech sem IA (Uber); item de IA no seguro sem causa confirmada (hipótese: título em tom de tese).

## 2026-11-17 — edição de teste (dry run da v5.5.1), follow-ups removidos
Tema/achado: Qwen4-Max lançado só como API fechada (após prometer open source) e o alerta de bolha do Robin Li ficaram de fora, embora o LLM os tenha escolhido como follow-up.
Por que não bateu: o guard de repetição por entidades (2+ em comum com as últimas 7 edições) remove sem olhar o título, contradizendo a exceção "informação nova" do prompt. O teto geográfico não teve relação.
Critério novo: tratado no passo 2.2 (v5.5.3): campo `follow_up` + exceção no guard (máx. 1 por edição, só quick_find, título distinto). **Ainda aberto:** AI Gate corta tech sem IA (Uber/Zipline); item de IA no seguro sem causa confirmada.

## 2026-11-17 — dry run do #69 (v5.5.3) e revisão do processo
Tema/achado: (1) o resumo de 320 caracteres cortava o abstract antes do resultado (Ask Precisely foi descartado por "sem capacidade nomeada"); (2) radar saiu sem url/display_url, o e-mail renderizaria link vazio; (3) o texto de um follow-up dizia "a edição anterior cobriu…" (meta-linguagem vazada, causada pelo Exemplo 17 / contrato do follow-up; e a edição citada era a 234, não a anterior); (4) a abertura da edição se apoiou num item só do Reddit que o revisor reprovou (unverified); (5) o main_find virou paper de desenvolvedores (Termination Lag); (6) `entities` inclui nome de fonte ("TechCrunch"); (7) IA no seguro confirmado como "opinião setorial → descarte".
Por que não bateu: o prompt cresceu 41% em um dia (4,5 mil → 6,4 mil palavras no `curation_template`; proibições de 26 para 42) com 5 commits de prompt, e cada rodada de teste foi uma amostra única com entrada diferente — não dava para separar efeito da mudança, aleatoriedade e feed do dia.
Critério novo: tratado no passo 2.3 (PR do replay): (1) e (2) viram parâmetro e guard de código, sem texto de prompt. **Congelado até 5 edições reais:** (3), (4), (5), (6). Depois, passo 2.4 (limpeza do prompt) medido no replay.


## 2026-11-18 — edição #241
Tema/achado: o achado do dia (GPT-6.2 Astra e Sol) saiu com o bullet "o título não detalha diferenças de capacidade, preço ou disponibilidade entre elas" — meta-linguagem falando com o leitor sobre o input da AYA.
Por que não bateu: a proibição de mencionar "o título" entrou na v5.5.1 só para o `why_watch` do radar; nada impede o mesmo no main_find e nos quick_finds. E o `prompt_lint` conta meta-linguagem no `body`/`signal` e no radar, mas não nos `bullets` do main_find, onde este caso apareceu — o replay não pegaria.
Critério novo: **congelado até 5 edições reais** (junto com o item (3) da entrada anterior). Candidatos: (a) lint conta `bullets` em `meta_linguagem` (ferramenta, não muda produção); (b) estender a regra do radar para todo texto do leitor, medido no replay no passo 2.4.

## 2026-12-07 — replay retroativo do passo 2.6 (#91)
Tema/achado: o #91 mudou `prompts/curation_template.txt` sem passar pelo replay contra a base, que a regra de 17/11 exige. Foi uma exceção decidida pela Isis em 03/12, mas o PR foi mergeado (não ficou em rascunho) e está em produção desde a edição de 04/12.
Critério novo: rodar `scripts/prompt_replay.py` comparando o prompt atual com o de antes do #91 (precisa de `DEEPSEEK_API_KEY`) e registrar o resultado aqui. Se o replay mostrar regressão, reverter as 2 linhas.

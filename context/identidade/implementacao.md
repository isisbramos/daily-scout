# Etapa 14 · AYA paralela

**v0.7 · 26/12/2026 · Fase A integrada. Primeira entrega recebida após reexecução.**

## Janela de calibração

**14.1 e 14.2 · 26/12/2026 a 01/01/2027.** Sete oportunidades de comparação. Em 02/01, consolidar as respostas. Se faltarem evidências, prorrogar uma única vez até 04/01. Encerrar mesmo se o resultado continuar inconclusivo, mantendo a versão vigente. A agenda fica preservada. O feedback pode chegar depois da leitura.

- Registrar edição, data, recebimento, versão, avaliação de Isis (melhor, equivalente ou pior), motivo, erro factual, contexto disponível e categoria de valor. Uma comparação válida exige as duas versões legíveis da mesma pauta e um julgamento registrado. Duplicatas e falta de entrega ficam no registro operacional. Uma avaliação negativa ou erro factual não se exclui do denominador.
- Aprovação editorial exige pelo menos cinco comparações válidas e 70% melhores entre todas as válidas. Com cinco, seis ou sete comparações são necessárias quatro, cinco ou cinco melhores, respectivamente. Empates entram no denominador. Registrar o desempenho em utilidade imediata e impacto futuro. Se faltar uma categoria, completar com comparação controlada separada antes de generalizar.
- Conferir precisão, clareza, voz e viabilidade técnica. A preferência de Isis mede o ganho percebido no fluxo real. Para atribuir efeito ao prompt ou estimar custo da futura edição pública, repetir com entradas equivalentes segundo o [protocolo](protocolo-comparacao.md). O custo adicional da cópia privada fica separado do custo da candidata.
- Resultado possível: aprovar para a próxima comparação, ajustar, rejeitar ou encerrar sem conclusão. Aprovação da experiência não autoriza envio público. Uma falha de isolamento interrompe a LAB.

## Registro da rodada

### 26/12 · Edição 279 · Busca por imagem

- **Entrega.** A [execução privada](https://github.com/isisbramos/daily-scout/actions/runs/51937700683) falhou na primeira tentativa após gerar o texto. A reexecução entregou uma cópia, conferida na caixa de entrada. A causa inicial continua sem confirmação. Contar uma única comparação. Verificar o próximo envio automático.
- **Comparação.** Título e corpo iguais, como previsto. O quadro oficial sugeriu testar a API antes de contratar outro fornecedor. A LAB tratou a modalidade de busca como escolha de design, mas repetiu parte da explicação sobre preço e combinação de imagem com texto.
- **Feedback de Isis.** Percebeu que a LAB explorou um pouco mais a visão de produto. Classificação interpretativa para a rodada: melhor, com ganho leve nessa dimensão. A leitura foi assistida, com as versões identificadas. Não extrapolar para leitores ou para as demais dimensões.
- **Confiabilidade.** A [auditoria da edição oficial](../../debug/edition_279_audit.json) sinalizou excesso de inferência ao dizer que o preço elimina uma barreira de custo. Paridade de preço por consulta não estabelece custo total de integração ou operação. A LAB também requer cautela nesse ponto.
- **Hipótese para uma rodada futura.** Quando a capacidade muda uma tarefa, mostrar o que o usuário deixa de precisar fazer. Exemplo sugerido após a comparação e considerado interessante por Isis: alguém poderia apontar uma luminária numa foto e pedir uma versão em madeira, sem saber descrever seu formato. É uma hipótese de experiência a testar, não uma funcionalidade comercial comprovada. Não atribuir esse exemplo ao texto da LAB nem alterar a instrução durante a rodada.

## Preparação técnica da Etapa 14

A [fila única do roadmap](../../data/roadmap.md#fila-única-de-mudanças-editoriais) ordena intervenções editoriais. A tabela abaixo organiza pré-requisitos técnicos. A montagem equivalente, a revisão histórica e a calibração sem alterar a saída podem avançar durante a medição.

**Plano de trabalho proposto em 25/12.** Estas tarefas apoiam as [dez entregas](../../data/roadmap.md#implementação-da-inteligência-editorial). Podem avançar isoladamente enquanto a LAB coleta feedback. Não alterar a rodada em curso. Os critérios abaixo distinguem a conclusão técnica de cada tarefa da validação do efeito editorial.

| Trabalho | DoR · Pode começar quando | DoD · Evidência para encerrar |
| --- | --- | --- |
| 1. Congelar a referência | Commit da base identificado, casos datados, ordem, relógio, memória e configuração controláveis. | Capturar localmente mensagens e parâmetros antes de chamar o modelo. Duas execuções idênticas produzem a mesma entrada e uma alteração deliberada é detectada. Zero chamadas externas, envios e escritas oficiais. |
| 2. Corroboração, art. 6º | Ensaio da [matriz](matriz-rastreabilidade.md) reproduzido, critério de origem conhecido e política explícita para origem desconhecida. | Testes distinguem duplicação no mesmo canal, veículos citando uma origem e apurações independentes. Só o terceiro cenário demonstra corroboração. Preservar a circulação como sinal distinto e verificar a barreira na seleção e substituição do destaque. |
| 3. Auditoria com memória | Dez ocorrências do Figma identificadas, histórico da data separado de fatos posteriores e categoria para dados ausentes. | Classificar as dez, com justificativa, em novidade, repetição, desdobramento ou inconclusivo. Testar um fato novo real ou simulado. O relatório separa ocorrências de histórias únicas e exclui lacunas das omissões confirmadas. |
| 4. Comparação controlada | Base capturada, chave do [Golden Set](conjunto-referencia.md) isolada da geração e versões identificadas. | Ensaio com respostas simuladas mantém ordem igual em cada par e inversa no segundo. Detecta saída ausente, erro, empate e violação. Produz a ficha cega dos oito casos e registra custo e tempo indisponíveis sem tratá-los como zero. Antes da curadoria integral, cumprir também a [calibração 14.6a](controles-curadoria.md). Comparação com modelo real fica em rodada própria. |
| 5. Modularização sem mudança editorial | Referência atualizada após cada correção aceita. Contratos, blocos e ordem definidos na [arquitetura](arquitetura-prompts.md). | Comparar mensagens antes e depois, incluindo espaços, exemplos, memória e parâmetros. Exigir igualdade e nenhuma chamada adicional. Rodar testes, ensaio sem envio e replay aplicáveis antes de integrar. Manter mudanças de comportamento em PR separada. |

### Captura T1

26/12/2026 · [Base do código](https://github.com/isisbramos/daily-scout/tree/11cc6cb3b44e4451f1d03de917cb31c9b049e7d6) e [referência de teste](../../tests/fixtures/curation_v1.json). Na raiz, com as dependências do projeto e modelo padrão, executar `python -m scripts.prompt_snapshot`. A [ferramenta](../../scripts/prompt_snapshot.py) intercepta a primeira solicitação de curadoria antes do SDK. Não captura os demais agentes, a resposta do modelo ou uma edição publicada.

Usar os oito objetos v1 de 17/11, ordem direta e inversa sem histórico. O terceiro cenário usa ordem direta, contagens e memória simuladas. Relógio fixo às 11h UTC, configuração de Lançamentos do checkout. O teste compara duas montagens por cenário e confere as impressões digitais das mensagens e da solicitação completa, incluindo endpoint, parâmetros e ordem. Uma diferença interrompe a verificação. Nenhuma chamada ao modelo, gravação de mensagens ou envio.

Para investigar uma diferença, comparar localmente os objetos de `capture(caso)` das duas versões. `--manifest` mostra somente identificadores e impressões digitais. Não sobrescrever a base para fazer o teste passar. Versionar uma nova referência após revisão de uma mudança intencional. A [ficha de T3](referencia/calibracao-omissoes.md) fica fora das entradas de geração.

**Sequência aprovada.** Capturar a montagem atual sem rede antes de corrigir o artigo 6º. Isso permite atribuir cada diferença à mudança que a originou. A primeira correção de comportamento é a corroboração. A revisão de omissões pode começar em paralelo nos registros históricos. A voz e a curadoria integral seguem 14.3 e 14.4.

**Pronto para promover.** Para alteração editorial, o [protocolo v1](protocolo-comparacao.md) exige base pareada, evidência por caso, testes do repositório, avaliação privada aplicável, custo, tempo e reversão demonstrada. Respeitar a janela de medição em curso e a regra de uma mudança editorial por vez. Uma falha em princípio inegociável bloqueia a promoção. A decisão pública permanece separada e cabe a Isis.

### Ensaio T2

26/12/2026 · Art. 6º · [Estados no roadmap](../../data/roadmap.md#t2--corroboração-de-evidências). A T1 passou na [suíte do merge 3967d84](../../ci/test_runs.jsonl) com 527 testes. O ensaio da matriz foi reproduzido na base 5d47bd1. Duas entradas do Reddit podiam liberar o destaque.

**Governança aprovada por Isis.** Uma intervenção editorial ativa, flag desligada por padrão e relatório HTML comparativo. A candidata exige simultaneamente DRY_RUN=true e AYA_T2_CORROBORATION=true no pipeline. Sem a flag, conservar a base. Em envio real, ignorar a flag mesmo que definida por engano. Nenhum workflow deve ligá-la. A simulação do pipeline completo pode consumir API. Para o teste offline, executar apenas os comandos abaixo na raiz com as dependências de desenvolvimento.

```sh
python -m scripts.prompt_snapshot
python -m pytest tests/test_t2.py
python -m scripts.t2_report /tmp/AYA-T2.html
```

O [gerador](../../scripts/t2_report.py) alterna a flag apenas no processo local, recria os itens por versão e usa o mesmo agrupamento e a mesma barreira do pipeline. O HTML mostra a fotografia da rodada v1. Gera o arquivo mesmo diante de divergência de decisão e retorna erro nesse caso. Conferir também os testes do prompt e de isolamento, que ficam fora dos 12 casos. Nenhum envio, modelo ou memória oficial nesses comandos.

**Critério operacional da candidata.** A circulação continua no score. A instrução e o exemplo 9 qualificam a circulação apenas na simulação. Para o destaque do Reddit, exigir duas origens independentes com referências distintas para a mesma alegação. A URL normalizada elimina duplicatas antes do agrupamento. Os registros revisados são um mapa separado da coleta, passado por quem executa o ensaio em `reviewed_evidence` (URL exata para [Evidence](../../corroboration.py), com alegação, origem canônica, referência e confirmação de independência). Identificadores de veículos, títulos similares e campos enviados pelo modelo não comprovam independência. Sem revisão, a origem é desconhecida e não soma confirmação. URL do destaque sem vínculo com a coleta fica inelegível na simulação. A regra especial continua restrita às fontes já sujeitas à barreira.

**Resultado técnico.** Base 5/12, candidata 12/12, sete correções, cinco decisões estáveis e nenhuma regressão observada nos casos sintéticos. A substituição percorre notas elegíveis, respeita repetições e a barreira é reaplicada após o revisor final. Sem substituto, registrar abstenção e encerrar apenas a simulação antes de renderizar, sem fallback ou nova tentativa. Essa contenção é provisória. Não define publicação em outra seção.

**Ainda sem validação pública.** Verificar origens com textos reais da data, inclusive a correspondência entre alegação revisada e redação final. Não existe classificador automático de independência. Antes de ativar, demonstrar continuidade sem destaque e coerência de assunto, abertura e seções, tratar conflitos conforme arts. 21 e 22, medir custo e tempo pelo protocolo v1 e validar reversão em privado. O relatório não mede percepção de leitores. Para voltar à referência, remover a flag e reproduzir a captura T1. Manter a referência congelada. Produção exige outra mudança autorizada por Isis.

#### Controles históricos da T2

**26/12/2026 · Após o merge da [#166](https://github.com/isisbramos/daily-scout/pull/166).** [Registro do CI](../../ci/test_runs.jsonl) para 16aaa5c com 543 testes aprovados. A flag permanece desligada por padrão. Não houve teste com modelo, coleta adicional, ativação ou mudança da LAB.

**Barreira do destaque.** Nos três pacotes de 17/11 ([A](../../tests/fixtures/replay/2026-11-17_a_items.json), [B](../../tests/fixtures/replay/2026-11-17_b_items.json) e [C](../../tests/fixtures/replay/2026-11-17_c_items.json)), testar cada item como candidato isolado, preservando URL, canal, contagem e canais agrupados. Comparar o bloqueio por `main_find_below_bar` com `reviews=None` e `reviews={}` (sem evidências revisadas). Contar URLs distintas no conjunto antes de interpretar.

| Insumo | Ocorrências | URLs distintas | Resultado |
|---|---:|---:|---|
| Reddit | 10 | 6 | Ambas as versões bloqueiam todas para destaque |
| Outros canais | 110 | 60 | Nenhum bloqueio por esta barreira específica |

Nenhuma das 120 entradas tem contagem acima de um. São controles de preservação do comportamento. Não permitem estimar o efeito da correção sobre republicações nem provar que a candidata reconhece apuração independente em notícias reais. Não houve reconstrução das edições completas.

**Texto publicado.** A [edição 221](https://buttondown.com/ramosdisis/archive/aya-221-gemini-4-carbon-assume-o-topo-do-indice/) no [arquivo](../../archive/editions.json) chamou blog oficial, Hacker News e Reddit de fontes independentes. A [memória](../../memory/editions.jsonl) aponta o blog da DeepMind como origem do destaque. O [revisor em observação](../../debug/edition_221_review.json) aprovou o item 0 e mencionou corroboração. O trecho não comprova três apurações independentes. Um índice externo pode sustentar a classificação do modelo sem confirmar três apurações sobre o lançamento. Não há base para declarar o fato falso ou atribuir o texto à barreira específica do Reddit. Usar como caso de redação.

**Próxima evidência.** Recuperar, para a mesma alegação, os textos e referências datados de uma cadeia de republicação e de uma apuração independente. Julgar as origens antes da comparação. Separar a verificação da frase publicada da elegibilidade do destaque. Manter a validação aberta se os insumos originais estiverem ausentes.

#### Fontes reais e agrupamento

**26/12/2026 · T2 · Validação parcial. Ativação bloqueada.** Base 1171cad. O [ensaio reproduzível](../../scripts/t2_sources.py) parte de um conjunto externo reconstruído, com classificação editorial prévia por alegação. Sem geração, custo de API, gravação de memória ou envio. O recorte não estima frequência de falhas na newsletter.

**Evidência até 29/01/2025.** Um [post do Reddit](https://www.reddit.com/r/nottheonion/comments/1ibygkl/we_tried_out_deepseek_it_worked_well_until_we/) compartilhou [o teste do Guardian](https://www.theguardian.com/technology/2025/jan/28/we-tried-out-deepseek-it-works-well-until-we-asked-it-about-tiananmen-square-and-taiwan) de 28/01. A [Ars Technica](https://arstechnica.com/ai/2025/01/the-questions-the-chinese-government-doesnt-want-deepseek-ai-to-answer/) relatou em 29/01 seu próprio teste. As duas redações observaram recusa do DeepSeek em ao menos uma pergunta sobre Tiananmen, com formulações diferentes. A conclusão se limita ao comportamento observado naquela ocasião. O compartilhamento não acrescenta uma terceira verificação.

**Controle por alegação.** A taxa de cerca de 85% na amostra da [Promptfoo](https://www.promptfoo.dev/blog/deepseek-censorship/) veio de uma única medição. [TechCrunch](https://techcrunch.com/2025/01/29/deepseeks-ai-avoids-answering-85-of-prompts-on-sensitive-topics-related-to-china/) e Ars atribuem esse percentual ao estudo. A Ars é origem independente para a recusa pontual, mas não para o percentual. O teste de contagem reconheceu uma origem para a taxa.

| Pacote e tratamento dos títulos | Esperado pela evidência disponível | Atual | T2 |
|---|---|---|---|
| Reddit + Guardian, originais | Bloquear | Libera | Bloqueia |
| Mesmo par + Ars, originais | Liberar | Libera pelo par duplicado | Bloqueia, a Ars ficou fora do grupo |
| Trio com título comum simulado | Liberar | Libera | Libera por duas origens |
| Mesmo controle sem revisão | Bloquear | Libera | Bloqueia |

**Método.** Pontuações iguais e Reddit primeiro para acionar a barreira. O subreddit não integra a configuração da AYA. Inverter o par mantém o Guardian como vencedor e a barreira específica do Reddit deixa de se aplicar. O ensaio usa a configuração de agrupamento da base (0,70), sem simular a coleta ou o restante da curadoria. Passar pela barreira não assegura publicação. A chave foi atribuída durante a investigação, sem segunda revisão humana. As linhas são variações de um caso, não quatro notícias independentes.

**Reprodução.** Executar `python -m scripts.t2_sources /tmp/AYA-T2-Fontes-Reais.html` e `python -m pytest tests/test_t2_sources.py -rx`. Na [#172](https://github.com/isisbramos/daily-scout/pull/172), a falha com os títulos originais foi marcada como esperada e estrita. A aprovação técnica da suíte não encerra a validação. A revisão seguinte registra a retirada da marca.

**Proposta registrada na #172.** Verificar se uma ligação explícita entre alegações revisadas recupera evidência fora do grupo de títulos sem juntar assuntos parecidos. Usar como controles a taxa de 85%, a repetição do Guardian, ausência de revisão e inversão de ordem. Não reduzir globalmente o limiar nem alterar a ordem da edição nesta rodada. A implementação atual continua desligada.

#### T2.1 · Associação por afirmação

26/12/2026 · [Estados no roadmap](../../data/roadmap.md#t2--corroboração-de-evidências). A [#172](https://github.com/isisbramos/daily-scout/pull/172) foi integrada. Esta variante corrige a perda de evidência no caso reconstruído. O agrupamento, a circulação, o limiar de 0,70 e a ordem permanecem iguais.

**Contrato da simulação.** Passar [ReviewedClaims](../../corroboration.py) em `reviewed_evidence` somente para o pacote da edição em teste. O revisor indica uma afirmação por URL candidata e, para cada afirmação, os registros de evidência por URL. A mesma reportagem pode servir a duas afirmações com origens diferentes. Apenas URLs do pacote filtrado e dos grupos preservados são consultadas. Falta de vínculo, afirmação divergente ou registro não independente não soma confirmação. O mapa simples da T2 permanece restrito ao grupo original para comparação e reversão. A flag continua desligada por padrão e sem efeito em produção.

**Resultados.** Na simulação com títulos originais, o post e o Guardian continuam contando uma origem. A Ars entra como segunda origem para a observação pontual, sem alterar a contagem de circulação. A taxa permanece atribuída somente à Promptfoo. A chave foi fornecida ao ensaio. Não houve extração automática de afirmações, inferência pelo modelo ou revisão humana independente. São quatro variações de um único caso. A marca de falha esperada foi substituída por um teste que reproduz o bloqueio anterior e exige a correção na T2.1.

**Verificação.** Repetir os comandos de fontes reais acima e a captura T1. O HTML compara a lógica de produção, a T2 e a T2.1. Conferir também a substituição de destaque, ordem invertida, origem repetida, ausência de revisão e referência fora do pacote em `tests/test_t2_sources.py`. Para desativar toda a simulação, remover a flag.

**Ainda aberto.** Testar em outros assuntos com classificação independente e correspondência entre a afirmação revisada e o texto final. Não extrapolar o resultado para a operação diária. Permanecem os requisitos de continuidade da edição, custo, tempo, reversão e autorização de Isis antes de ativar.

#### T2.2 · Indícios de origem

26/12/2026 · [Estados](../../data/roadmap.md#t2--corroboração-de-evidências). Após a integração da [#174](https://github.com/isisbramos/daily-scout/pull/174), investigar quanto da revisão por afirmação pode ser sugerido com os textos disponíveis. Nenhuma ativação. O [detector](../../scripts/t2_signals.py) não gera Evidence, não decide elegibilidade e não é importado pelo pipeline ou pela LAB.

**Insumos.** Nos três arquivos de replay de 17/11, 6 de 120 entradas têm resumo ou trecho. Nenhuma das 10 entradas do Reddit, com seis URLs distintas, traz esses campos. Isso mede o arquivo, não a disponibilidade em todas as execuções. O [coletor](../../sources/reddit.py) registra o link do post, [a busca de trechos](../../article_fetch.py) pula o domínio e o [agrupamento](../../pre_filter.py) pode herdar resumos de outro item. Conferir a proveniência antes de atribuir um resumo ao vencedor.

**Desenho.** O [ensaio](../../scripts/t2_autonomy.py) usa links públicos e fragmentos curtos em inglês, selecionados manualmente, com cortes sinalizados. Fornece termos da afirmação. O detector vê URL, texto e termos. Procura marcadores de atribuição ou relato de teste. A [chave](../../tests/fixtures/t2_signals_key.json) é lida depois das previsões e não foi validada por outro revisor. As regras foram desenvolvidas com a amostra. Um indício de testes separados não comprova concordância entre resultados.

| Pares | Resultado observado | Limite |
|---|---|---|
| Guardian e Ars sobre recusa | Inconclusivo | A sigla Ars diverge do domínio. O vínculo revisado da T2.1 não é inferido. |
| TechCrunch e Ars sobre percentual | Sugere Promptfoo em ambos | Medição distinta dos testes pontuais. |
| Reuters e TechCrunch sobre usuários em fevereiro | Sugere OpenAI em ambos | Os canais de comunicação diferem. A contagem vem da empresa. |
| Guardian e Radio Free Asia | Sugere revisar testes separados | Reutiliza o Guardian. Regra ajustada neste desenvolvimento. |
| TechCrunch e Yahoo Finance em agosto | Inconclusivo em teste posterior sem ajuste | Texto idêntico no trecho indexado, empresa implícita. Sem acesso ao texto integral do Yahoo. |

**Decisão técnica.** Manter a ativação bloqueada. Três acertos de triagem em quatro comparações de desenvolvimento e uma abstenção no caso posterior. Não estimar precisão geral. Antes de ampliar, medir se a origem do resumo e o destino citado podem ser recuperados nos dados da edição. Avaliar com novos textos intactos e gabarito independente, sem confundir previsão, medição e confirmação. Manter os limites do protocolo v1.

**Reprodução.** Rodar `python -m scripts.t2_autonomy /tmp/AYA-T2.2-Origens.html` e `python -m pytest tests/test_t2_signals.py`. Sem API, chamada de modelo ou escrita oficial. O custo e o tempo da edição completa continuam sem medição. A suíte verifica comportamento e limites da triagem, não certifica autonomia.

#### T2.3 · Disponibilidade e proveniência

26/12/2026 · [Estados](../../data/roadmap.md#t2--corroboração-de-evidências). Medição retrospectiva de sete execuções reais, de 20 a 26/12, e ensaios separados de preservação de origem. A #176 foi integrada, com 617 testes no registro da main. A T2 continua sendo a única intervenção editorial. Nenhuma alteração da LAB, de agendamento, pesos ou prompts.

**O que chega à curadoria.** Em [#273](https://github.com/isisbramos/daily-scout/actions/runs/50615989481), [#274](https://github.com/isisbramos/daily-scout/actions/runs/50784935881), [#275](https://github.com/isisbramos/daily-scout/actions/runs/51039411887), [#276](https://github.com/isisbramos/daily-scout/actions/runs/51314641818), [#277](https://github.com/isisbramos/daily-scout/actions/runs/51570051661), [#278](https://github.com/isisbramos/daily-scout/actions/runs/51773786029) e [#279](https://github.com/isisbramos/daily-scout/actions/runs/51937577549), as 2.466 ocorrências brutas resultaram em 280 entradas finais. Houve 192 resumos registrados e 63 trechos obtidos. A reconstrução estima 145 entradas só com resumo, 47 com ambos, 16 só com trecho e 72 só com título e metadados. Ao todo, 208/280 (74,3%) tinham algum contexto textual. Repetições entre dias permanecem no denominador. A janela anterior de novembro não é comparável.

**Como sabemos.** O arquivo de candidatos registra o resumo, mas omite o trecho. Para reconstruir a disponibilidade de trechos, conferir a ordem antes do embaralhamento em cópia, as dez primeiras posições, os hosts pulados e as falhas no log. Dos 70 lugares, seis pulados e uma falha na primeira posição da #276. Vincular o destaque final por URL exata. Quatro destaques tinham resumo, dois tinham trecho e a #278 (óculos da Meta, posição 28) não tinha nenhum dos dois no item. Isso não prova ausência de contexto em outros itens, erro factual ou uso do texto pelo modelo. Não foi recuperada a mensagem integral.

**Circulação e coleta.** Três entradas finais tinham contagem superior a um e todas registravam um único canal distinto. Nas sete execuções, o Reddit retornou zero entradas antes dos filtros. O coletor pode ignorar falhas de cada comunidade e retornar uma lista vazia. O log agregado não distingue falha de ausência de conteúdo. O resultado não permite validar o formato do feed real nem medir a recuperação de links.

**Ensaios.** Na simulação T2 com rastreamento, o pré-filtro conserva o identificador e a URL do primeiro doador de resumo mesmo após uma fusão por URL e outra por título. O dado fica em memória, fora do prompt e da serialização. Não é atribuição da fonte primária. Não há reconstrução retroativa de doadores. O [protótipo local](../../scripts/t2_provenance.py) lê o marcador explícito de link em HTML simulado e se abstém sem destino externo único. Não integra o coletor, não acessa links nem certifica independência.

**Reprodução.** Executar `python -m scripts.t2_provenance /tmp/AYA-T2.3-Evidencias.html` com os [totais conservados](../../tests/fixtures/t2_coverage.json). Para recalcular enquanto os artefatos existirem, colocar em uma pasta privada os arquivos debugN.zip (artefato debug-N de cada execução) e logN (texto da tarefa run-pipeline), substituindo N pelo número de cada edição. Rodar `python -m scripts.t2_coverage PASTA` e comparar o JSON. O cálculo recusa logs incompletos ou totais incompatíveis. Não versionar ZIPs nem logs. Rodar `python -m pytest tests/test_t2_provenance.py` e a captura T1.

**Próxima verificação proposta.** Distinguir falhas e feeds vazios por comunidade em diagnóstico isolado antes de ampliar a leitura de links. Medir origem dos resumos e cobertura por item sem armazenar o texto integral. Sem autorização de produção, nova busca ou replay pago. A ausência de chamadas adicionais na simulação não substitui medição pareada de custo e tempo.

#### T2.4 · Integridade da coleta e rastreabilidade

26/12/2026 · Continuação da T2.3 na [PR #177](https://github.com/isisbramos/daily-scout/pull/177). [Estados](../../data/roadmap.md#t2--corroboração-de-evidências). A partir desta rodada, registrar resultados no repositório e na conversa, sem gerar novos relatórios HTML.

**Diagnóstico do Reddit.** Os sete logs de 20–26/12 mostram zero itens antes dos filtros. O coletor captura exceções por comunidade e o registro agregado de sucesso indica apenas que a função retornou uma lista. Não há evidência histórica suficiente para determinar se houve bloqueio, limitação de requisições, erro de leitura ou feed vazio. A simulação distinguiu esses resultados mantendo a lista e o número de chamadas iguais.

**Verificação isolada.** Após autorização de coleta real, executar no mesmo ambiente da coleta habitual `DRY_RUN=true AYA_T2_CORROBORATION=true python -m scripts.t2_reddit`. O comando consulta o RSS das comunidades habilitadas e imprime JSON com comunidade, estado e número de itens, sem modelo, envio, texto de erro ou acesso aos links citados. Não foi executado contra a rede nesta rodada. Observar código HTTP, timeout, falha de conexão, processamento, formato desconhecido, erro ou leitura parcial do feed. Só classificar como vazio um feed identificado e válido sem entradas. Um teste posterior mede a situação daquele momento, sem explicar retroativamente os sete dias. Nenhuma mudança nos workflows ou na LAB.

**Registro da simulação.** O [registro compacto](../../t2_trace.py) no pipeline exige simultaneamente DRY_RUN, DEBUG_SAVE e AYA_T2_CORROBORATION com valor true. A execução completa pode usar a API paga. O arquivo privado debug/t2_trace_*.json é separado dos artefatos antigos e não deve ser versionado. Inclui a ordem efetiva das entradas, canal, comprimentos após limpeza e truncamento, doador do resumo e identificadores derivados das URLs. Acompanhar seções da resposta do modelo, após filtros e na saída final, com lacunas para URLs ambíguas ou ausentes. Uma abstenção pode produzir registro parcial. A ausência de um estágio não significa rejeição editorial. O registro não prova que o modelo usou uma evidência, não contém o raciocínio interno e não substitui o material original. As referências permitem associação com URLs conhecidas e não devem ser consideradas anônimas.

**Custo estimado.** Com os sete ZIPs da T2.3, `python -m scripts.t2_trace_cost PASTA` mediu a montagem e serialização em memória, sem rede ou gravação em disco. O ensaio repete a saída final nos três estágios e usa origem presumida do próprio item, comprimentos de trecho ausentes e estados do Reddit desconhecidos. Mediana de 7.954 bytes por edição (7.241–8.599), cerca de 2,9 MB em 365 edições sem compressão, e 0,127 ms por registro no ambiente local. Não é política de retenção nem medição da latência da edição. O registro não acrescenta chamadas de IA. Conferir o custo pareado antes de promover.

**Validação.** Rodar `python -m pytest tests/test_t2_trace.py` e a captura T1. O teste com modelo simulado compara a requisição com e sem registro. Conferir isolamento, preservação do doador, troca do destaque, ausência de envio e identificação das falhas. Para desativar, retirar a flag. A confirmação operacional do Reddit e a revisão independente das evidências seguem abertas.

## Operação da LAB

O [workflow da LAB](../../.github/workflows/aya-lab.yml) é independente do envio oficial. Acompanha o término do fluxo diário da main. A cada edição, verifica a etapa de persistência, os arquivos de uso, a curadoria e o título na memória. O arquivo de uso é gerado após a aceitação pelo serviço de envio, o que não comprova chegada na caixa postal. Não basta a execução oficial estar verde. Simulações, duplicatas do agendador e falhas de envio não devem gerar cópias.

[O gerador](../../aya_lab.py) usa o HTML final e os dados salvos na mesma execução. Preserva assunto, abertura, título, corpo e demais seções. Só substitui o quadro “O que muda pra você?” do destaque. Acrescenta [AYA LAB] ao assunto e um aviso no corpo. Exclui votos e redirecionamentos de métricas, preservando links diretos. A versão inicial exige um quadro identificável. Se o template divergir, interromper e revisar. Não publica no site, não usa Buttondown e não grava memória editorial.

**Destino autorizado por Isis em 25/12.** Usar a mesma caixa privada da [leitura de LinkedIn](../../social/digest.py). O workflow resolve DIGEST_EMAIL_TO ou, quando vazio, SMTP_USER. AYA_LAB_TO é somente a variável interna que recebe esse valor. Não criar um novo secret. A LAB rejeita listas, nomes de exibição e endereços inválidos. Se a caixa do resumo mudar, a LAB acompanhará a mudança. Manter essa caixa exclusiva de Isis. O token de Actions precisa ler artefatos e criar a branch de reservas. A próxima execução oficial elegível após a integração poderá enviar a cópia. Para pausar, definir a variável AYA_LAB_PAUSED como true ou desabilitar o workflow. Para reverter, manter a pausa e reverter a PR da LAB.

**Orçamento e limites.** Uma chamada adicional por tentativa elegível, sem nova busca ou repetição automática, até 8 mil caracteres de contexto e 400 tokens de saída. A entrada é um recorte do texto oficial e do resumo salvo. Não inclui necessariamente os trechos que o modelo original viu. O teste mede a edição da análise e não reproduz a curadoria inteira. Conferir uso e latência nos logs do workflow antes de ampliar. O texto experimental exige leitura humana para avaliar sustentação e coerência.

**Proteção contra duplicação.** A [reserva](../../lab_receipts.py) cria um arquivo sem endereço ou conteúdo na branch separada aya-lab-receipts antes de chamar o SMTP. O nome contém somente o número da edição. Nunca integrar essa branch à main. Um erro após a reserva bloqueia a repetição automática mesmo se a mensagem não chegar. Conferir a caixa e o status antes de considerar qualquer reenvio. Uma nova tentativa pode consumir tokens mesmo sem novo envio.

**Aceite.** Conferir no primeiro ciclo que somente Isis recebeu uma segunda edição, com o assunto correto, um único impacto alterado, links diretos e nenhuma votação. Se houver problemas, pausar a LAB. A troca de prompt em produção depende de aprovação separada.

## Homologação antes da publicação

Isis escolheu começar pelo formato A para acelerar a leitura da edição completa e evoluir para C, que facilita comparar apenas o que mudou. O ambiente deve permitir avaliar cada mudança futura em privado antes de decidir se ela chega aos leitores.

```mermaid
flowchart TD
  O["Edição oficial do dia"] --> P["Envio normal aos assinantes"]
  O -->|Cópia para leitura| H["Homologação isolada"]
  V["Alteração em teste"] --> H
  H --> A["A · Edição experimental completa para Isis"]
  A -->|Evolução do formato| C["C · Comparação do Achado do Dia para Isis"]
  A --> R{"Avaliação de Isis"}
  C --> R
  R -->|Ajustar| V
  R -->|Inconclusiva| M["Manter versão atual"]
  R -->|Aprovar| S["Preparar mudança separada para produção"]
```

**A · Primeiro formato.** Isis recebe a edição oficial pelo envio habitual e uma segunda newsletter completa, identificada como teste e exclusiva para ela. Para o primeiro piloto, propomos reaproveitar a edição final, substituir apenas o Achado do Dia e conferir a coerência com o assunto e a abertura. Remover rastreamento e ações de produção. Se houver incoerência, sinalizar para revisão. Assim a leitura testa o destaque no contexto da edição inteira.

**C · Evolução.** Manter a edição oficial. Substituir o segundo e-mail completo por uma comparação dos dois destaques, com fontes e espaço para registrar preferência, empate ou perda de qualidade. A transição depende da avaliação de Isis. Não enviar os dois formatos de teste no mesmo dia.

## Alcance do piloto e próxima decisão

O formato A descreve a entrega de dois e-mails completos. O experimento inicial mantém a pauta e varia apenas o impacto para isolar o efeito dessa orientação. O formato C compara trechos. Nenhum dos dois formatos aciona por si só uma nova curadoria.

**Evolução incremental escolhida por Isis.** Após validar entrega e impacto, testar a voz com a pauta fixa (14.3). Com 14.6a concluída e a régua congelada, testar a curadoria integral a partir dos candidatos salvos de um dia (14.4). Refazer escolha e ordem das notícias, assunto, abertura, destaque e demais seções segundo a identidade aprovada. Usar as mesmas evidências disponíveis e registrar lacunas nos insumos. Preservar o teste isolado como referência. Essa geração integral exige implementação e avaliação próprias. Não há data de envio definida.

## Primeiro experimento editorial

O mesmo Achado do Dia fica mais útil quando a AYA pode explicar uma transformação ainda sem aplicação imediata? Manter a notícia, as fontes, o modelo e o espaço editorial iguais nas duas versões. Variar apenas a orientação para escolher e explicar o impacto. A seleção de pauta pode ser testada depois.

## O que já existe

- O [replay](../../scripts/prompt_replay.py) compara execuções repetidas com entradas fixas, usa a API paga e não envia newsletter nem grava memória. Verificar se as duas versões mantêm a pauta fixa. O replay de curadoria inteira, sozinho, não isola a qualidade do texto.
- O [fluxo diário](../../.github/workflows/daily-scout.yml) configura retenção dos arquivos de saída e diagnóstico por 30 dias. O [pipeline](../../pipeline.py) pode enviar trechos de artigos ao modelo que não constam do arquivo de itens. O histórico disponível pode ser incompleto.
- O [fluxo do resumo social](../../.github/workflows/social-digest.yml) exemplifica envio SMTP separado. Isis aprovou o mesmo destino privado para a LAB.

## Validação e evolução propostas

1. **Preparar casos sem envio.** Usar as edições 270 (utilidade imediata) e 276 (impacto científico) como referências. Congelar os insumos disponíveis e registrar fonte, data, modelo e versão. Se faltarem evidências, reproduzir as duas variantes com o mesmo pacote reconstruído e identificar o exercício como simulação. Manter a edição histórica apenas como referência.
2. **Comparar em ambiente isolado.** Comparar o destaque original e o experimental sobre o mesmo fato. No formato C, propor ordem alternada e identificação oculta até o fim da leitura. Repetir com outras edições. Registrar se houve ganho, empate ou perda, com uma frase de justificativa. Medir tokens, custo e tempo por execução antes de ampliar o piloto.
3. **Validar o isolamento.** Simular destinatário ausente, divergente ou múltiplo e confirmar bloqueio. Sem credenciais de publicação, gravação na memória oficial, rastreamento de produção, atualização do site ou contagem de votos. A falha do teste não interrompe a edição normal.
4. **Calibrar por e-mail após autorização.** Executar a homologação automaticamente todos os dias, inclusive aos fins de semana e sem mudanças novas, após a confirmação do envio oficial. Enviar somente a Isis, no máximo uma vez por edição, mesmo em caso de reexecução. A homologação não exige avaliação diária de Isis e não pode atrasar a edição oficial. Conferir o destinatário e o orçamento antes da ativação.
5. **Decidir a adoção.** Comparar com a [avaliação editorial](avaliacao.md). Exigir impacto sustentado pelas fontes, clareza e preservação da utilidade imediata. Revisar exemplos de regressão, custo e tempo. Preferência de Isis é evidência de calibração e não demonstra percepção dos leitores. Se inconclusivo, manter a edição vigente.

## Pronto para propor a troca

Demonstrar isolamento com testes, evidências comparáveis em diferentes pautas, resultados do replay e limites de custo e tempo acordados antes da adoção. Documentar como restaurar a versão anterior. Diante de perda factual, suspender a variante para revisão. Produção só muda com aprovação explícita de Isis em mudança separada.

## Depois do primeiro piloto

O [roadmap da etapa 14](../../data/roadmap.md#implementação-da-inteligência-editorial) concentra as dez entregas, estados e critérios para avançar.

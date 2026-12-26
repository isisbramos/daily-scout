# Sistema de Avaliação da AYA

**Etapa 11 de 14 · v1.0 · Direção definida com Isis em 22/12/2026**

Avaliar cada edição automaticamente. Isis pode intervir quando perceber uma deficiência ou uma escolha excepcional. A publicação segue sem depender dessa revisão. Esta definição ainda não foi implementada nem validada como conjunto.

## O que observar na edição publicada

| Dimensão | Pergunta |
|---|---|
| Relevância | O que o leitor ganhou ao saber disso? |
| Discernimento | O ângulo escolhido entrega o valor mais forte que as evidências permitem neste contexto? |
| Pensamento sistêmico | Quando cabia, a AYA conectou efeitos relevantes e sustentáveis? |
| Clareza | O leitor consegue entender a ideia sem perder nuances essenciais? |
| Confiabilidade | As fontes sustentam as afirmações e as incertezas estão visíveis? |
| Personalidade | O texto preserva a voz da AYA? |

Uma aplicação imediata pode valer mais que uma análise de impacto futuro. Não exigir profundidade extra em toda notícia. O texto publicado permite avaliar a escolha visível, mas não revela quais alternativas a AYA considerou.

Acompanhar a evolução por dimensão, sem nota única. Separar feedback, assinaturas, cancelamentos e correções conforme a disponibilidade dos [dados](../../data/metricas.md). Nenhum sinal isolado determina qualidade.

## Calibração antes da curadoria integral

**Plano proposto.** Em 14.6a, verificar se a régua distingue respostas aceitáveis de falhas deliberadas nos [pares de controle](controles-curadoria.md). Esta evidência é pré-requisito para 14.4. Em 14.6b, concluir a cobertura dos 15 dilemas e a sinalização de regressões. A janela da LAB permanece inalterada.

## Resposta a quedas recorrentes

**Início · A.** Apenas sinalizar a queda no Content Report. Sem diagnóstico automático, proposta de mudança ou experimento. A intervenção de Isis é facultativa.

**Destino · D.** Investigar causas, testar alternativas em ambiente controlado e apresentar resultados para aprovação de Isis. Essa capacidade depende de autorização futura. Nenhum alerta ou teste autoriza mudanças em produção.

## Proposta para o primeiro alerta

Mostrar dimensão, período, comparação com o período anterior e exemplos das edições afetadas. Antes de ativar alertas, calibrar com edições históricas a janela, a quantidade mínima de casos comparáveis e o critério de recorrência. Ausência de dados não caracteriza queda.

No futuro, o AYA Studio poderá exibir o histórico e comparar leituras alternativas registradas na decisão. A [Biblioteca de Dilemas](dilemas.md) permitirá testar se o julgamento muda quando o contexto muda. Nenhum teste foi executado nesta etapa.


## Impacto do Achado do Dia

**23/12 · Teste proposto para a etapa 14.** Aplicar somente ao Achado do Dia. Usar as dimensões existentes de discernimento, pensamento sistêmico e confiabilidade.

Comparar duas versões curtas com as mesmas fontes disponíveis na ocasião. Verificar se o leitor consegue explicar o que mudou, por que isso importa e qual consequência ainda depende de confirmação. Se a conclusão servir igualmente para muitas notícias, pedir a ligação concreta entre fato e impacto. Não premiar previsões, extensão ou número de camadas.

Usar a [edição 276](../../data/fila-editorial.md) e um contraponto de utilidade direta, como a integração Figma e Slack da edição 270. Se faltar o material original, marcar o teste como simulação. Sem execução até aqui.

## Evolução do Content Report

**26/12/2026 · Direção aprovada, implementação pendente.** Ver [balanço e prioridades](../../data/roadmap.md#balanço-editorial-de-26122026) e [relatório original](../../reports/content_report_20261226.md). Usar a fila única da etapa 14. A avaliação da edição pública e a comparação privada da LAB têm amostras distintas.

### P0 · Omissões com memória e calibração (T3 e 14.6a)

O relatório sinalizou 11 ocorrências de Figma. A amostra anterior de dez está contida nesta janela, que acrescenta a #276. São sete títulos literais distintos. Uma ocorrência indica uma hipótese de omissão. Para julgá-la, consultar a [memória](../../memory/editions.jsonl), inclusive Lançamentos, e a versão da fonte disponível até o fechamento daquela edição.

| Auditorias | Tema | O que conferir |
| --- | --- | --- |
| [261](../../debug/edition_261_audit.json) (2 itens) | Vídeo no agente e canvas no ChatGPT | Confrontar com #258 e #257, respectivamente. Houve novidade material? |
| [265](../../debug/edition_265_audit.json), [267](../../debug/edition_267_audit.json) | Prototype with more creative control | O prefixo muda. Verificar se o conteúdo muda e se houve publicação. |
| [268](../../debug/edition_268_audit.json) | Permissão de IPs | A publicação na #272 é posterior. Avaliar a #268 com o que se sabia naquele dia. |
| [271](../../debug/edition_271_audit.json), [273](../../debug/edition_273_audit.json), [274](../../debug/edition_274_audit.json), [275](../../debug/edition_275_audit.json) | Agente no Slack | Conferir o que mudou desde a #270. |
| [274](../../debug/edition_274_audit.json), [276](../../debug/edition_276_audit.json) | Autorização gerenciada no ChatGPT | Comparar com Lançamentos da #273. |

**Para começar**, congelar os casos, os textos disponíveis e os critérios das seis dimensões. Incluir controles com novidade real, descarte justificado e abstenção. Obter julgamento humano independente antes de revelar a nota automática. Os 80% de concordância de 23/12 cobrem apenas títulos.

**Pronto quando** cada ocorrência tiver evidência e classificação (já coberta, atualização relevante, omissão real, descarte justificado ou inconclusiva), com revisão humana das divergências. Comparar antes e depois nos mesmos casos, incluindo P/T/C com texto, erros por classe e exemplos de novidades indevidamente suprimidas. Registrar lacunas e decidir se a régua pode orientar seleção. Não ajustar pesos com base na contagem bruta.

### Próximas verificações

| Frente | Evidência para começar | Critério de pronto |
| --- | --- | --- |
| P1 · Justificativas (14.6a) | Seleção inicial, filtros e edição enviada | Indicar onde ocorreu cada divergência entre motivo registrado e conteúdo final. Distinguir falha editorial, alteração posterior e registro insuficiente. |
| P1 · Cobertura (14.9) | 33 acontecimentos monitorados, 12 correspondências, 21 alertas | Localizar a etapa de cada perda (fonte ausente, coleta, pré-filtro, seleção ou reconhecimento), decisão legítima ou falta de evidência. Abrir a composição dos totais e verificar o material coletado das sete fontes já habilitadas antes de sugerir novas fontes. |
| P1 · Audiência | Origem dos votos e rastreamento dos cliques | Separar editora, leitor e origem desconhecida. Investigar acessos internos e automáticos. Manter totais de cliques em ambiente privado. |
| P2 · Introduções (14.3) | Mesmas edições nas duas versões | Comparar se a abertura explica o valor da edição, evita repetir o título e continua fiel ao conteúdo após filtros. |

**Limite da cobertura de 26/12.** [content_report.py](../../content_report.py) mostra apenas `missed[:15]`. Procurar a saída original de [coverage_check.py](../../coverage_check.py) da mesma execução. Se indisponível, manter seis casos sem identificação. Uma nova consulta constitui outra amostra. Em ciclos futuros, preservar a lista completa para auditoria e resumir no e-mail.

**O que o relatório precisa revelar.** Para cada sinal, mostrar janela, versão da régua, amostra, evidência, confiança e decisão possível. Usar exemplos para avaliar discernimento, conexões entre impactos e ganho concreto de compreensão do leitor. Explicitar incertezas, vieses e exceções justificadas, inclusive promoções de Lançamentos e abstenções. Testar contrapontos antes de propor cotas de diversidade, exigir números em toda pesquisa ou mudar temas por engajamento. Uma recomendação automática segue como hipótese até validação.

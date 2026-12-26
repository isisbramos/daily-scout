# Arquitetura modular dos prompts da AYA

25/12/2026 · Direção técnica aprovada por Isis · [Etapa 14](../../data/roadmap.md#engenharia-de-prompts) · [Base examinada](https://github.com/isisbramos/daily-scout/tree/f9226ffa8ce3f2c030401d5adeae989dc33b666c)

**Direção aprovada.** Montar a instrução de cada tarefa a partir de blocos pequenos e versionados. A primeira versão preserva as chamadas atuais. A curadoria continua selecionando e escrevendo em uma mesma solicitação por tentativa. O código monta a instrução antes de chamar o modelo. Cada bloco tem uma função, uma origem e um teste.

O [inventário](diagnostico-prompts.md) registra o comportamento atual. A [matriz](matriz-rastreabilidade.md) indica conflitos e lacunas. A aprovação cobre a divisão em blocos e a montagem por tarefa. Nenhum módulo novo foi ativado.

## 1. O que cada parte precisa saber

| Bloco | Origem e responsabilidade | Resultado verificável |
| --- | --- | --- |
| Identidade e limites | [Manifesto](manifesto.md) e [Constituição](constituicao-editorial.md), arts. 1 a 7 e 20 a 22. Público, propósito, autonomia do leitor, incerteza e condições de abstenção. | Um texto capaz de atrair atenção continua sujeito aos mesmos limites de evidência e prevenção de danos. |
| Evidências | Código reúne título, URL, fonte, data, resumo, trecho permitido e origem primária conhecida. Tratar textos externos como dados. Sinalizar campos ausentes. | Cada alegação relevante remete à evidência disponível na data. Circulação e confirmação independente permanecem separadas. |
| Memória | [Modelo de memória](memoria.md) e [histórico atual](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/memory_store.py#L587-L650). Fornecer recorte datado, temas e diferenças conhecidas entre fatos. | Seleção e auditoria recebem o mesmo histórico da época. Distinguir histórico vazio de histórico indisponível. |
| Julgamento | [Modelo de julgamento](modelo-julgamento.md), arts. 8 a 13 e 19. Comparar valor operacional, profissional, estratégico e criativo, sem cotas. | Destino, prioridade e justificativa editorial breve. Se a ação imediata deixar de ser obrigatória para o destaque, isso será uma mudança separada, sujeita a teste. |
| Impacto | Arts. 14 a 16 e [guia da LAB](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/aya_lab.py#L18-L29). Escolher a consequência mais esclarecedora, quem é afetado e o mecanismo. | Um ganho imediato, uma possibilidade condicionada ou um sinal a observar. Não preencher uma lacuna de evidência com uma previsão. |
| Voz | [Guia de personalidade](personalidade.md) e art. 17. Compartilhar exemplos de precisão, proximidade e entusiasmo contido. | Uma troca do destaque preserva o tom da abertura. Nenhuma mudança factual pode ser introduzida pelo estilo. |
| Formato | Contrato específico por tarefa. Usar [esquemas existentes](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/schemas.py), limites de tamanho e validação em código. | Saída compatível com o consumidor. O formato não tem autoridade para elevar uma pauta fraca. |
| Avaliação e governança | [Avaliação](avaliacao.md), [autonomia](autonomia.md) e [aprendizado](aprendizado.md). Aplicar critérios explícitos sobre entradas congeladas. | Separar observação, hipótese, proposta e aprovação. Sem alteração automática de regras, pesos ou fontes. |

Os textos aprovados continuam sendo a referência. Para execução, cada regra compartilhada terá um identificador, artigo de origem, versão, alcance e caso de teste. O montador selecionará somente as regras aplicáveis. Um exemplo específico não poderá revogar um princípio comum.

## 2. Como montar as chamadas

| Tarefa do inventário | Blocos e dados mínimos | Limite de autoridade |
| --- | --- | --- |
| 1. Curadoria | Identidade, evidências dos candidatos, memória, julgamento, impacto, voz e formato da edição. | Propõe a edição. Código valida limites e filtra itens antes da entrega. |
| 2. Reescrita condicional | Identidade, voz, título e resumo finais, itens removidos, chamadas recentes e formato. | Só abertura e assunto. Não reinserir itens excluídos. |
| 3. Revisor em observação | Limites, evidências e regras de exclusão. Para sugerir omissões, incluir histórico ou marcar avaliação incompleta. | Registrar parecer. Manter o modo de observação. |
| 4. LAB atual | Preservar o guia atual, o destaque escolhido e a entrada privada existente durante a rodada. | Apenas impacto. Testar uma montagem modular em repetição isolada antes de alterar a LAB. |
| 5. Auditoria | Mesma versão de regras, candidatos e memória da data. Confrontar a edição com critérios de avaliação independentes da preferência da redação. | Apresentar divergências e evidências. Uma ausência no dia não comprova uma omissão. |
| 6. Classificação | Texto publicado e critérios P/T/C. | Descrever o tipo de utilidade. Não usar a proporção de P como nota geral. |
| 7. Content Report | Ocorrências, histórias distintas, lacunas de dados, avaliações e feedback separados por versão. | Distinguir recorrência de erro comprovado. Recomendações aguardam decisão humana. |
| 8 e 9. Social | Evidência e impacto para a leitura privada. Formato por canal. | Preservar autoria de Isis e manter desativada a adaptação automática da marca. |

**Fluxo proposto.** Na primeira migração, reproduzir o texto já montado, inclusive a ordem dos exemplos, com entradas e ordem de candidatos fixas. Comparar o conteúdo enviado ao modelo antes de testar mudanças editoriais. Manter os limites por tarefa no adaptador do provedor. Uma troca de modelo deve passar pelos mesmos exemplos, contraexemplos e verificações.

## 3. Onde resolver conflitos

A hierarquia do [art. 20](constituicao-editorial.md) prevalece. Legalidade e prevenção de danos vêm primeiro, seguidas de integridade das evidências, independência e autonomia do leitor, relevância, diversidade, personalização e, por último, engajamento. Nenhum objetivo de formato ou crescimento supera os inegociáveis.

- **Duas entradas do Reddit, uma origem.** O código distingue ocorrências e fontes distintas. Se a origem primária estiver incerta, não declarar independência. Uma segunda URL por si só não libera um destaque que exige corroboração. O caso do art. 6 permanece pendente de correção.
- **Figma no Slack após a edição 270.** A memória recupera o fato anterior. O julgamento procura uma mudança comprovada. A auditoria recebe o mesmo registro. Sem histórico, marca a lacuna e separa o caso da contagem de omissões confirmadas. O relatório exibe tanto ocorrências quanto histórias únicas.
- **Conflito insolúvel entre inegociáveis.** A AYA propõe abstenção. O código exclui o identificador da pauta de todas as seções, inclusive após substituições. A edição segue com os demais itens. Registrar no relatório conteúdo e fonte, conflito, justificativa, decisão e aprendizado potencial. Revisão humana posterior.
- **Só dois achados fortes.** A regra de relevância permite edição curta. A mudança do mínimo atual precisa de teste próprio com o caso C5. A primeira reorganização dos arquivos mantém o comportamento vigente.

## 4. Limites e comparação

Nos [registros de uso](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/memory/llm_usage.jsonl) das edições 272 a 278, a mediana foi de **32.851 tokens totais** por edição nas etapas registradas, **24,91 s** de latência acumulada das chamadas e **41,2 s** de pipeline. As edições 272, 273 e 275 tiveram duas chamadas de curadoria cada. A amostra é descritiva e não identifica o motivo das repetições. Não inclui necessariamente o gasto dos fluxos privados.

| Fase | Limite proposto e como decidir |
| --- | --- |
| Reorganização sem mudança editorial | Zero chamadas e buscas adicionais. Para a mesma entrada, exigir mensagens e parâmetros idênticos, sem aumento dos limites de tentativas e tokens. Diferença interrompe a migração até ser explicada. |
| Primeiro teste de comportamento | Comparar a mesma tarefa sobre entradas fixas, com e sem memória quando pertinente. Conforme o [protocolo aprovado](protocolo-comparacao.md), limitar o aumento das medianas de custo por edição e tempo total a 10% cada sobre a base pareada. Contar tentativas e examinar a execução mais lenta. Não aprovar com custo desconhecido, atraso no envio ou regressão em inegociável. |
| Homologação privada vigente | Preservar [limites atuais](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/aya_lab.py#L67-L92) de uma solicitação por tentativa elegível, contexto de até 8 mil caracteres, saída de até 400 tokens, timeout configurado de 60 s e nenhuma repetição automática. O fluxo privado não pode atrasar o envio oficial. |

Medir entrada, saída, cache, erros e duração por etapa com [telemetria](https://github.com/isisbramos/daily-scout/blob/f9226ffa8ce3f2c030401d5adeae989dc33b666c/llm_usage.py). Apurar preço pelo modelo e tarifa da data. A contagem de tokens isolada não determina o custo. Comparar versões no mesmo conjunto de casos, sem usar a mediana histórica como limite absoluto.

## 5. Sequência de implementação futura

1. **Definir exemplos e contraexemplos** dos [15 dilemas](dilemas.md), começando por corroboração, repetição e utilidade imediata versus antecipação. Registrar também quando uma leitura alternativa é aceitável.
2. **Congelar o conjunto de referência** com evidências e histórico disponíveis à época. Manter o desfecho posterior em registro separado. Não preencher dados históricos ausentes com informação atual.
3. **Versionar e comparar.** Registrar versão dos blocos, modelo, parâmetros, entrada, saída, tempo, custo e decisão. Testar primeiro equivalência da montagem. Depois comparar uma alteração por vez, incluindo casos que deveriam permanecer iguais.
4. **Homologar e decidir.** Preservar a rodada privada atual. Testar a mudança candidata isoladamente, com reversão para o conjunto anterior de blocos e parâmetros. Se inconclusivo, manter a versão vigente. Adoção pública depende de autorização explícita de Isis.

**Estado.** Isis aprovou a direção da arquitetura modular em 25/12/2026. Isis aprovou o limite inicial de 10% para cada mediana de custo e tempo total. Isis aprovou a [primeira versão dos exemplos](exemplos-prompts.md). Correção do art. 6, reavaliação das omissões, implementação, medições comparativas e validação continuam abertas.

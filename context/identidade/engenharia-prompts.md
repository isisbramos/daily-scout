# Engenharia de prompts da AYA

25/12/2026 · Investigação transversal da [Etapa 14](../../data/roadmap.md#engenharia-de-prompts). Leitura estática da versão [380c07b](https://github.com/isisbramos/daily-scout/tree/380c07bafef5fe4bead102e0900a9ac8d786c999). Nenhuma alteração de comportamento.

**Pergunta de investigação.** Quando uma notícia amplia a visão de quem constrói produtos, mas ainda não justifica uma ação, a AYA consegue selecioná-la, explicar o ganho e reconhecer a qualidade dessa explicação na auditoria?

**Atualização de 25/12.** [Inventário completo do código atual e diagnóstico com edições reais](diagnostico-prompts.md). Abaixo, o recorte que originou a investigação.

## Primeiro recorte | Achado do Dia

O [modelo de julgamento](modelo-julgamento.md) admite tanto o ganho imediato quanto uma nova forma de entender o que pode mudar. Acompanhar um mesmo princípio ao longo do fluxo ajuda a localizar onde ele se perde.

| Momento | Evidência na implementação | O que testar |
| --- | --- | --- |
| Seleção | [prompts/curation_template.txt](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/prompts/curation_template.txt#L26-L37) pergunta qual decisão muda. Para pesquisa, admite capacidade concreta ou resultado explícito e descarta teoria sem aplicação nomeada. | Uma descoberta relevante para produto sobrevive à seleção antes de chegar à redação? Comparar com uma pesquisa vaga que deve ficar de fora. |
| Redação oficial | [prompts/system_instruction.txt](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/prompts/system_instruction.txt#L34) já permite dizer que não há decisão agora, desde que indique o que observar e por quê. O [prompts/curation_template.txt](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/prompts/curation_template.txt#L290-L300) pede consequência prática. | A resposta explica o mecanismo ou apenas menciona custos e fornecedores? |
| Revisão | [prompts/final_review_prompt.txt](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/prompts/final_review_prompt.txt#L1-L15) confere violações e omissões. A [reescrita da abertura](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/prompts/intro_rewrite_prompt.txt) tem outra função. | Separar erros de seleção, profundidade do impacto e tom da abertura. |
| Homologação | [aya_lab.py](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/aya_lab.py#L18-L30) pede uma consequência, para quem e por qual mecanismo, em até três frases. O destaque já foi escolhido. | O texto curto preserva a conexão mais reveladora que a fonte sustenta? |
| Auditoria | [audit_agent.py](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/audit_agent.py#L176-L190) retoma o teste de decisão. A análise de [omissões](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/audit_agent.py#L275-L289) também pergunta qual decisão o leitor poderia tomar. | Uma leitura que amplia repertório recebe avaliação justa? Conferir a justificativa, além da nota. |

**Hipótese 1.** A seleção e a auditoria podem privilegiar ações fáceis de nomear. A escrita já tem espaço para reconhecer incerteza. Uma mudança só na última frase não recupera uma pauta eliminada antes. Falta comparar candidatos reais, inclusive descartes, para estimar se isso acontece.

**Hipótese 2.** A informação disponível pode limitar a profundidade. A [entrada da curadoria](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/pipeline.py#L664-L690) pode conter um trecho da matéria. O [arquivo de candidatos](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/pipeline.py#L1323-L1343) conserva o resumo quando disponível, sem esse trecho. A [LAB](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/aya_lab.py#L61-L67) recebe também a redação oficial sem a linha de impacto, que pode carregar parte do contexto e influenciar o enquadramento. O envio do trecho à curadoria tampouco garante seu uso, pois a instrução de impacto delimita as evidências permitidas.

**Consequência para a leitura da LAB.** A comparação diária mostra qual texto Isis prefere no fluxo real. Para atribuir a melhora ao prompt, repetir a mesma tarefa com a mesma notícia, evidências, modelo e parâmetros, variando apenas a instrução. Em teste separado, fixar a instrução e variar a presença do trecho. Registrar se a informação necessária estava disponível. Manter intacta a rodada privada em andamento.

## Primeiro exemplo para calibração

Cenário ilustrativo inspirado na edição 270, com o agente do Figma acionado em uma conversa no Slack. As frases abaixo são exemplos construídos.

- **Genérico.** “Isso pode aumentar a produtividade do time de design.”
- **Leitura candidata.** “Quando uma sugestão no Slack pode virar uma alteração no design, vale combinar com o time o que ainda é comentário e o que já é um pedido de mudança.”
- **Limite.** Não afirmar que qualquer comentário altera um arquivo automaticamente. O acionamento do agente é parte do fato. Aceitar outra leitura se for mais bem sustentada.

Teste de especificidade sugerido para a avaliação humana. Se a frase couber em várias notícias trocando apenas o nome da ferramenta, procurar o mecanismo que ficou de fora. O [replay](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/scripts/prompt_replay.py) já repete entradas fixas e o [lint](https://github.com/isisbramos/daily-scout/blob/380c07bafef5fe4bead102e0900a9ac8d786c999/scripts/prompt_lint.py#L41-L59) verifica, entre outros sinais, a presença da linha de impacto. A presença da linha, sozinha, não mede esse ganho.

## Critérios de encerramento da investigação

| Entrega | Evidência de conclusão |
| --- | --- |
| [Inventário, concluído](diagnostico-prompts.md) | Listar instruções ativas em arquivos e em código, entradas, saídas, ponto de execução e alcance. Identificar caminhos opcionais e experimentais. |
| [Matriz de rastreabilidade, concluída](matriz-rastreabilidade.md) | Ligar princípios prioritários a instruções, exemplos, verificações e lacunas. Justificar cada proposta de preservar, reformular, consolidar, retirar ou mover para código, memória ou avaliação. |
| [Arquitetura modular, direção aprovada por Isis em 25/12](arquitetura-prompts.md) | Definir o que é comum e o que depende da tarefa, precedência em conflitos e limites de custo e latência. Um módulo não exige uma chamada adicional. |
| [Exemplos e contraexemplos, v1 aprovada por Isis](exemplos-prompts.md) | Documentar pares com justificativa e limites de inferência para cada comportamento em teste. |
| [Conjunto de referência, v1 aprovada por Isis em 25/12](conjunto-referencia.md) | Fixar casos reais de utilidade imediata, impacto emergente, evidência insuficiente e descarte, com fontes disponíveis à época e critérios para aceitar leituras diferentes. |
| [Versões e comparação, v1 aprovada por Isis em 25/12](protocolo-comparacao.md) | Especificar como reproduzir a versão de referência, comparar qualidade, regressões, custo e tempo e reverter uma candidata. Registrar o que depende de validação futura. |

**Desenho documental completo.** O [protocolo](protocolo-comparacao.md) e os limites de custo e tempo foram aprovados por Isis em 25/12/2026. A [primeira verificação](implementacao.md#preparação-técnica-da-etapa-14) compara as mensagens montadas sem executar chamadas de modelo. A [arquitetura](arquitetura-prompts.md) foi aprovada como direção, sem autorização para alterar a produção. A validação dos comportamentos segue aberta.

**Resultado do rastreamento.** A edição 273 destacou a Anthropic. O revisor e a auditoria pediram a integração Figma e Slack, já destacada na 270. A causa da exclusão não está registrada. A [análise das 30 auditorias](diagnostico-prompts.md) propõe conferir as omissões com o histórico de cada dia antes de ajustar a seleção.

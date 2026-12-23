# Arquitetura de Aprendizado e Evolução Editorial

**Etapa 13 de 14 · v1.0 aprovada por Isis em 23/12/2026**

A aprovação encerra o desenho conceitual, incluindo o piloto mensal. A execução e a validação ficam para a [etapa 14](implementacao.md).

## Decisão

A AYA deverá revisitar o que publicou, deixou no Radar, descartou ou se absteve de publicar. Acompanhar o que aconteceu depois permitirá avaliar a qualidade do julgamento original. O leitor só pode reagir ao que viu. Aprender apenas com essas reações pode reforçar as escolhas anteriores e tornar omissões invisíveis.

A [Constituição, art. 18-A](constituicao-editorial.md#art-18-a--independência-epistemológica), orienta essa investigação. A decisão não concede permissão para mudar fontes, critérios ou pesos em produção.

## Proposta para a investigação

| Momento | O que comparar |
|---|---|
| Na decisão | Preservar data, fontes, evidências disponíveis, incertezas, alternativas, destino e motivo. Indicar qual sinal justificaria rever a escolha. |
| Na revisão | Examinar amostras de itens publicados e omitidos, inclusive os que não ganharam repercussão. Separar o que já era conhecido dos fatos posteriores. Procurar confirmações e contraexemplos independentes. |
| Na avaliação | Confrontar desdobramentos, feedback de leitores, leitura da criadora, histórico, experimentos e críticas dos avaliadores. Registrar divergências e lacunas. |
| Na aprendizagem | Distinguir decisão defensável, sinal ignorado, conclusão exagerada e evidência insuficiente. Encaminhar hipóteses à Biblioteca de Dilemas e comparar alternativas em simulação, respeitando a Matriz de Autonomia. |

Uma pesquisa experimental pode merecer o Radar hoje e o destaque após validação independente. O sucesso posterior, sozinho, não prova erro na escolha inicial. A revisão precisa identificar qual evidência já disponível teria justificado outra decisão e qual valor isso ofereceria ao leitor de produto.

## Primeiro exercício de revisão · Proposta de 23/12

Retomar os [dois casos da memória v1.0](memoria.md#dois-exercícios-no-papel). Primeiro avaliar a escolha ocultando os acontecimentos posteriores. Depois revelar as novas evidências e indicar o que mudou. Por último, registrar se há evidência de valor para o leitor.

| Caso | Julgamento com os dados da época | Desfecho simulado | O que falta saber |
|---|---|---|---|
| P-270 · Figma no Slack | O destaque tinha uso concreto. A fonte não demonstrava aumento de produtividade. | Uma equipe passou a trocar menos de aplicativo. | Houve ganho de tempo ou qualidade para leitores? |
| D-001 · Interface neural, caso fictício | A ausência de replicação justificava cautela. Avaliar se já havia um sinal útil para o Radar. | Outro laboratório replicou o resultado. | Havia uma decisão que o leitor poderia tomar antes da replicação? |

O caso da [edição 276](../../data/fila-editorial.md) traz outra possibilidade. Uma pauta pode ter merecido o destaque e o texto ter perdido o ângulo mais valioso. Registrar separadamente seleção, interpretação e clareza. A crítica de Isis é evidência da sua leitura. A percepção dos demais leitores continua em aberto.

## Decisões de Isis · 23/12

- **Decisão individual.** No caso D-001, o descarte era justificável com as evidências da época. A replicação simulada altera a escolha atual. Preservar o julgamento original e anexar a revisão.
- **Padrão coletivo.** Se vários descartes depois ganham relevância, investigar quais sinais estavam disponíveis. Comparar também os casos semelhantes que não avançaram. A frequência de sucessos posteriores, sozinha, não autoriza mudar o critério.

## Lacunas de cobertura

Isis definiu a sequência B → C → D. Frequência, custo e critérios de transição permanecem em estudo.

| Fase | Capacidade | Resultado esperado |
|---|---|---|
| B · Pesquisa externa | Procurar periodicamente fatos relevantes além das fontes habituais. | Lista de possíveis lacunas com fonte, data e valor para o leitor. |
| C · Comparação | Comparar a cobertura com newsletters, veículos, instituições e comunidades. | Identificar temas e perspectivas ausentes sem tomar popularidade como prova de valor. |
| D · Investigação conjunta | Cruzar os dois levantamentos com o histórico das escolhas. | Investigar onde a lacuna surgiu e testar explicações concorrentes antes de propor mudanças. |

**Ponto de partida.** A [checagem atual](../../coverage_check.py) já cobre parte de B. Compara manchetes de lançamentos por palavras do título. Sem o conjunto anterior ao pré-filtro, uma ausência pode ter origem na coleta ou na filtragem. Registrar causa desconhecida quando faltarem evidências. Distinguir também a notícia coberta cujo impacto foi pouco explorado, como apontado por Isis na edição 276.

## Formação intelectual da AYA

**Direção aprovada por Isis em 23/12/2026.** Construir progressivamente uma base interna com três componentes complementares.

| Componente | Conteúdo | Exemplo de uso |
|---|---|---|
| Conhecimento técnico | IA, tecnologia e gestão de produto | Identificar o que uma ferramenta permite fazer e sob quais condições. |
| Repertório multidisciplinar | Filosofia, história, economia, geografia, psicologia e pensamento sistêmico | Investigar quem consegue usar a tecnologia e como o impacto varia entre grupos ou territórios. |
| Métodos de análise | Modelos mentais, análise causal, efeitos de segunda ordem e busca de contraexemplos | Formular uma hipótese e identificar o que poderia refutá-la. |

**Exemplo de aplicação proposto.** No Achado do Dia sobre Figma e Slack, distinguir a capacidade documentada de editar um arquivo a partir de uma conversa da questão de governança que ela suscita. Investigar quem autoriza a edição antes de afirmar que houve mudança de responsabilidade. Um método sugere perguntas. Só evidências sustentam afirmações sobre o caso. Evitar exigir que toda notícia percorra todas as disciplinas.

**Proposta em estudo · Base mínima interna.** Isis pode reunir perguntas de interesse, conceitos, sinônimos e referências com fonte, data e motivo. Ligar essas fichas à [memória](memoria.md) sem duplicar edições. Reservar parte da pesquisa externa para temas fora da seleção inicial. Comparar busca por termos com busca semântica usando casos conhecidos. Se esta recuperar conexões úteis com poucos falsos positivos, testar os trechos recuperados como contexto para uma análise com fontes (RAG). Nenhuma tecnologia ou integração aprovada nesta etapa.

## Como incorporar aprendizados

**Decisão de Isis · 23/12 · Opção D.** Classificar o aprendizado pelo efeito que terá sobre a AYA.

| Tipo | Destino | Limite de autonomia |
|---|---|---|
| Conhecimento novo | Registrar na memória interna com fonte, data, evidência e grau de confiança. Preservar versões anteriores. | Pode incorporar sem aprovação individual, dentro das permissões vigentes. |
| Hipótese ou padrão aparente | Guardar como hipótese e procurar contraexemplos. | Não converter em instrução editorial. |
| Mudança de comportamento | Descrever o efeito esperado, testar em ambiente controlado e apresentar resultados a Isis. | Exige aprovação explícita antes de entrar em produção. |

Exemplo da edição 276. Registrar a percepção de Isis de que o impacto ficou genérico é guardar feedback. Passar a exigir uma análise social em todo destaque seria mudar o comportamento, mesmo se essa instrução estivesse numa ficha de memória. A [Matriz de Autonomia](autonomia.md) continua valendo para fontes, correções e princípios.

## Piloto mensal aprovado

- **Revisão mensal assistida.** Selecionar um Achado do Dia e uma omissão documentada. Alternar temas, fontes e destinos, incluindo casos sem repercussão. Priorizar prazos vencidos ou novos sinais registrados. Se não houver descarte documentado, marcar a lacuna e consultar a checagem de cobertura sem inferir o motivo da ausência.
- **Tempo e custo estimados.** Reservar 10 minutos por caso e 10 para consolidar, total de 30 minutos mensais de análise. Participação de Isis facultativa na revisão. Usar registros e relatórios existentes e consulta manual de fontes abertas, sem novas chamadas pagas de IA ou busca nessa revisão. Medir esforço real. Orçar separadamente eventuais experimentos e a AYA paralela antes de ativá-los.
- **Avaliação e relato.** Usar as seis dimensões do [Sistema de Avaliação](avaliacao.md). O Content Report deverá resumir escolha, evidência da época, fato posterior, leitura atual, incerteza e eventual decisão pendente. Quedas recorrentes continuam gerando somente sinalização na primeira versão. A revisão mensal é separada do alerta automático.
- **Experimento futuro.** Quando autorizado, usar a AYA paralela com os mesmos insumos, variar um critério por vez e comparar ganho, regressões, custo e tempo. No primeiro teste de impacto, limitar a variação ao Achado do Dia. Mostrar também um caso em que a utilidade imediata é maior. Se as evidências forem insuficientes, manter o comportamento vigente. Nenhum teste, envio ou mudança de produção ativado.

## Critérios de conclusão do desenho

- Definir como selecionar casos, quando revisitá-los e como identificar acontecimentos que nem chegaram à curadoria.
- Usar o [registro da etapa 12](memoria.md) e detalhar a origem das evidências e como lidar com dados ausentes, vieses de seleção e de retrospectiva.
- Demonstrar com um caso publicado e um omitido como separar qualidade da decisão, desfecho e utilidade percebida.
- Definir o que o Sistema de Avaliação mede, o que o Content Report apresenta e quais mudanças exigem aprovação humana.
- Estimar custo, tempo e esforço de revisão. Submeter o desenho à aprovação de Isis antes da etapa 14.

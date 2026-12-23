# Arquitetura de Memória e Conhecimento da AYA

**Etapa 12 de 14 · v1.0 aprovada por Isis · 23/12/2026**

Isis aprovou a arquitetura conceitual e os exercícios no papel. A implementação, a calibração dos limites e os testes em produção permanecem pendentes. A segunda API continua como hipótese.

Como recuperar uma decisão editorial meses depois e reconstruir o que a AYA sabia quando decidiu? Esta etapa define o registro e a busca. A [etapa 13](aprendizado.md) avaliará as decisões. A implementação fica para a etapa 14. A memória autobiográfica permanece como possibilidade futura.

## Repertório interno

**Direção de Isis em 23/12 · [Backlog #144](https://github.com/isisbramos/daily-scout/issues/144).** A AYA pode reter uma descoberta mesmo que nunca a publique. A memória é interna. A seleção editorial e a retenção atendem a objetivos distintos.

As seis dimensões propostas por Isis orientam o registro. A factual preserva o acontecimento, a temporal situa sua evolução e a relacional liga entidades e eventos. A editorial registra o destino do item e a decisória preserva a justificativa, as evidências e a confiança na data da escolha. A metacognitiva registra a avaliação posterior, vinculada ao original.

**Primeiro teste proposto.** Selecionar de zero a cinco conhecimentos adicionais na mesma chamada de curadoria. Testar registros compactos, sem duplicação, e recuperação por tema e data. Comparar custo, latência, armazenamento e qualidade editorial com a versão anterior em ambiente controlado. Nenhuma alteração na edição enviada.

**Hipótese futura.** Outro modelo poderia identificar lacunas compartilhadas pela curadoria e pela seleção de memórias. Em uma amostra com itens retidos e descartados, ocultar a primeira escolha do segundo avaliador. Examinar divergências à luz das fontes e de evidências posteriores. Medir descobertas úteis, ruído e custo adicional. Usar outra API não garante independência de vieses. Não há autorização para enviar dados a outro provedor.

## DoR · Quando começar

- Identificar o que a memória atual preserva e quais dados faltam para reconstruir uma decisão.
- Separar um caso publicado e um omitido, reais ou simulados, com as fontes e evidências disponíveis na data da escolha.
- Listar as consultas necessárias para a revisão por prazo e por nova evidência.

## Registro de referência

| Campo | Exemplo hipotético |
|---|---|
| Identificador e data da decisão | D-001 · 15/01/2027 |
| Tecnologia e entidades relacionadas | Interface neural · laboratório A |
| Fonte e evidências disponíveis | Estudo inicial do laboratório A, sem replicação independente conhecida |
| Maturidade | Experimental |
| Potencial transformador | Alto |
| Aplicabilidade imediata | Baixa |
| Decisão | Descartar |
| Justificativa | Falta de validação independente |
| Confiança na decisão | Moderada |
| Condição para reconsideração | Validação independente ou aplicação comercial |
| Próxima revisão | Em 90 dias, ou antes se surgir o sinal previsto |

O registro deve distinguir publicação, Radar, descarte e abstenção. Cada revisão terá data, fonte, nova evidência e vínculo com a decisão original, preservando o histórico.

## Desenho mínimo aprovado

A [memória atual](../../memory/README.md) resume edições. O [pipeline](../../pipeline.py) consulta as últimas sete. Os [relatórios de auditoria](../../debug/edition_270_audit.json) podem preservar parte da justificativa, sem garantir uma explicação por descarte. Falta ligar cada escolha às evidências da época e às revisões.

- **Registro obrigatório.** ID, data da decisão, tema, entidades, referência à fonte, evidência disponível, destino editorial, decisão de guardar, justificativa curta, confiança e incerteza. Origem nos itens recebidos e nas escolhas registradas pela curadoria. Em retrospectivas, marcar lacunas como “não registrado” e identificar qualquer reconstrução. Nunca inventar justificativas.
- **Opcionais.** Maturidade, impacto potencial, aplicabilidade, relações e termos equivalentes. Quando houver acompanhamento, indicar prazo ou sinal para reabrir. Um item pode ser descartado da edição e retido no repertório.
- **Revisão separada.** Anexar ID original, data da revisão, origem e data de conhecimento da nova evidência, leitura atualizada e motivo. Consultas históricas só recuperam o que já se sabia na data pedida.
- **Busca inicial.** ID para reconstruir histórico, prazo para listar revisões vencidas, tema e entidade com sinônimos explícitos para achar sinais. Filtrar por fonte e destino. Se a correspondência for ambígua, conferir antes de vincular. Medir falhas de recuperação antes de adicionar busca semântica ou grafo.

## Dois exercícios no papel

**P-270 · Publicado em 17/12/2026.** A [edição 270](../../memory/editions.jsonl) registra a integração do agente Figma ao Slack, fonte figma_releases. A [auditoria](../../debug/edition_270_audit.json) atribui o destaque à utilidade imediata em ferramenta já usada. Confiança original e efeito sobre produtividade não registrados. Guardar para acompanhar a passagem da conversa à edição de design é uma proposta retrospectiva.

**D-001 · Omitido da edição e retido internamente.** Caso fictício da tabela acima. Em 15/01/2027, só o estudo do laboratório A sustentava a alegação. Faltava validação independente. A decisão original continua registrada mesmo que a tecnologia amadureça.

Os prazos e acontecimentos abaixo são simulações. Cada linha ilustra duas formas alternativas de localizar o mesmo registro.

| Caso | Consulta por prazo | Consulta por nova evidência com termos diferentes | Revisão simulada |
|---|---|---|---|
| P-270 | Em 16/01/2027, listar revisões de 30 dias. Recuperar P-270. | “Alterações de layout pelo chat” encontra P-270 pelo vínculo entre chat e Slack, com Figma confirmado. | Em 16/01, um teste fictício de uma equipe mostra menos trocas de aplicativo. Registrar o efeito local, sem inferir ganho geral de produtividade. |
| D-001 | Em 15/04/2027, listar revisões de 90 dias. Recuperar D-001. | “Controle por sinais cerebrais” encontra “interface neural” pelo sinônimo cadastrado e pelo laboratório A. | Em 10/03, um estudo fictício do laboratório B replica o resultado. Reabrir para o Radar antes do prazo. A replicação ainda não demonstra uso comercial. |

Na etapa 13, avaliar a escolha original com a evidência original e depois o que mudou. Os testes acima demonstram o desenho, sem execução de software.

## Opções de indexação para evolução

- Filtros estruturados por data, fonte, tecnologia, classificação, decisão e próxima revisão.
- Busca semântica para encontrar o mesmo tema descrito com outras palavras.
- Relações entre empresas, pesquisas, tecnologias e acontecimentos, avaliando a utilidade de um grafo de conhecimento.
- Histórico versionado para recuperar apenas as evidências conhecidas em cada data.

## Critérios de conclusão atendidos

- Documentar os campos obrigatórios e opcionais, a origem dos dados e como indicar informações ausentes.
- Definir quais índices são necessários na primeira versão e justificar o que pode esperar.
- Demonstrar no papel, com os dois casos do DoR, a recuperação por prazo e por nova evidência descrita com termos diferentes.
- Reconstruir a decisão original e a revisão sem misturar fatos posteriores ao registro inicial.
- Registrar o desenho escolhido e os exemplos para a etapa 13, com aprovação de Isis.

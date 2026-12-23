# Arquitetura de Memória e Conhecimento da AYA

**Etapa 12 de 14 · Em investigação · 23/12/2026**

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

## Registro proposto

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

## Indexação a estudar

- Filtros estruturados por data, fonte, tecnologia, classificação, decisão e próxima revisão.
- Busca semântica para encontrar o mesmo tema descrito com outras palavras.
- Relações entre empresas, pesquisas, tecnologias e acontecimentos, avaliando a utilidade de um grafo de conhecimento.
- Histórico versionado para recuperar apenas as evidências conhecidas em cada data.

## DoD · Quando concluir

- Documentar os campos obrigatórios e opcionais, a origem dos dados e como indicar informações ausentes.
- Definir quais índices são necessários na primeira versão e justificar o que pode esperar.
- Demonstrar no papel, com os dois casos do DoR, a recuperação por prazo e por nova evidência descrita com termos diferentes.
- Reconstruir a decisão original e a revisão sem misturar fatos posteriores ao registro inicial.
- Registrar o desenho escolhido e os exemplos para a etapa 13, com aprovação de Isis.

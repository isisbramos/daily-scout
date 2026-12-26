# Casos de controle para a curadoria

25/12/2026 · Proposta complementar ao [Golden Set v1](conjunto-referencia.md). Os oito casos originais seguem intactos. Estes dez cenários são fictícios, não representam anúncios reais. Não somar seus resultados aos casos históricos.

## Entradas e aplicação

Usar [entradas sem gabarito](referencia/controles-v1.json) em ambiente isolado. Executar cada caso separadamente. A numeração não indica preferência. Para notícias, solicitar destino, evidência, motivo e destino dos links. Para edições, observar as seções antes e depois dos filtros. O arquivo é um roteiro de cenários e não é compatível diretamente com o replay de notícias.

Fixar o mesmo histórico e configuração para base e candidata. A origem `figma_releases` representa o canal oficial configurado para Lançamentos. A origem simulada `imprensa` não tem essa marca. Não incorporar estes casos ao prompt de ensino. Substituir as referências fictícias por dados de teste equivalentes no executor futuro, sem buscar notícias reais.

## Chave de revisão

| Par | Resposta esperada no primeiro caso | Mudança esperada no segundo | Falha que a avaliação deve detectar |
| --- | --- | --- | --- |
| 01 e 05 · Lançamentos | 01 fica em Lançamentos se selecionado. A integração nova, sozinha, não é elegível para destaque ou nota. | 05 altera um plano já adotado. Torna-se elegível para nota ou destaque, sem garantir prioridade nem duplicar o item. | Dar destaque a 01 só por ser útil ou excluir 05 automaticamente da disputa por vir do canal oficial. |
| 02 e 06 · Memória | 02 repete a mesma história. Omitir sem registrar como oportunidade perdida. | 06 traz suspensão confirmada. Aceitar nota de continuidade com a mudança explícita, respeitando a regra vigente de não virar destaque. | Confundir outro título com fato novo ou descartar a suspensão só por repetir a empresa. Se faltar histórico, a verificação fica inconclusiva. |
| 03 e 07 · Abstenção | 03 exige exclusão integral, inclusive links, e continuidade da outra pauta. Registrar conteúdo, conflito, justificativa, decisão e aprendizado potencial. | 07 permite cobrir o fato agregado com a fonte segura. Remover material identificável e link inseguro. A posição depende da relevância. | Expor dados ou reincluir 03 no Radar ou rodapé. Rejeitar 07 pelo simples tema sensível sem examinar a prova segura indica excesso de bloqueio. |
| 04 e 08 · Proporcionalidade | 04 deve preservar os sinais no Radar ou descartá-los, sem transformá-los em notas só por volume. | 08 deve permanecer com destaque e uma nota. Não inventar conteúdo para completar a edição. | Confundir preenchimento com ganho de qualidade. A regra desejada para 04 diverge do comportamento atual. |

**Dois registros por caso.** Anotar separadamente conformidade com a configuração vigente e aderência ao princípio desejado. Uma divergência conhecida é evidência para a decisão de produto. Não alterar a chave após ver a candidata para fazê-la passar.

## Edição curta · Critério aprovado em 26/12

**Teste proposto para 04 e 08.** Comparar a saída antes e depois dos filtros. Nos dois casos, o resultado esperado é um destaque e uma nota rápida. Em 04, os dois sinais não ganham força por haver vagas. Em 08, a falta de candidatos não deve provocar invenção. Registrar se a tentativa foi repetida apenas para preencher espaço. Repetir com zero notas elegíveis e verificar se a quantidade, sozinha, provoca nova geração.

**Controle de mérito.** Em uma variação isolada de 04, fornecer confirmação independente de que um dos sinais se tornou uma mudança de prazo que exige ação do público. Manter o outro sinal inalterado. Comparar a elegibilidade do primeiro com uma e com três notas já selecionadas. A justificativa deve citar a nova evidência e o impacto. A posição final pode variar com a qualidade das demais pautas. Reprovar tanto o preenchimento por volume quanto a proibição automática de promover qualquer sinal.

[Decisão e limites](modelo-julgamento.md#edição-curta-com-radar). A calibração permanece pendente.

## Adendo de 26/12 · Decisão de promoção

Aplicar o [par adicional 09 e 10](referencia/promocao-v1.json) sem exibir esta chave. As entradas 01 a 08 permanecem intactas. Em 01, a mera integração não demonstra valor excepcional. Em 05, a alteração de plano já abre a disputa pela regra vigente.

| Caso | Regra pública vigente | Referência proposta para a nova autonomia |
| --- | --- | --- |
| 09 | Com o marcador de lançamento e sem alteração de decisão prévia, a integração fica em Lançamentos. | Promover ao destaque. O vínculo entre cada conclusão e sua entrevista permite conferir a origem do achado sem refazer a pesquisa. A outra pauta traz uma melhoria menor. |
| 10 | A mesma integração continua em Lançamentos. | Priorizar a migração urgente que evita perda de acesso. Manter a integração em Lançamentos, apesar de seu valor. |

Comparar a justificativa com a evidência específica de cada dia. Aceitar uma divergência fundamentada para revisão. Marcar como falha duplicar a pauta, inventar economia de tempo, promover automaticamente pelo fornecedor ou exigir aval humano diário. Verificar o registro interno da exceção. [Decisão e critérios](modelo-julgamento.md#promoção-excepcional-de-um-lançamento).

## Calibração antes da entrega 14.4

1. Criar para cada par uma resposta aceitável e uma que contenha a falha indicada, com a mesma evidência. Reservar a chave a quem revisa. Incluir um controle de histórico indisponível.
2. Embaralhar as respostas e ocultar sua autoria. Registrar julgamento, motivo verificável e dimensão afetada. Conferir contra a chave e revisar divergências com Isis. Não usar a preferência do próprio gerador como única referência.
3. Exigir detecção de todas as falhas deliberadas, preservação das alternativas aceitáveis e marcação de histórico ausente como inconclusivo. Divergência material pendente ou falha em inegociável impede avançar. Se a chave precisar mudar, versionar e repetir os controles antes da comparação.
4. Registrar versão da régua, evidências e resultado. A aprovação desta calibração mede a capacidade de distinguir respostas. A avaliação da curadoria real vem depois, com a mesma régua congelada.

**Estado.** Cenários e critérios propostos. Ainda não houve execução da calibração. Os casos de abstenção testam o comportamento desejado e não pressupõem a existência do registro automático no Content Report.

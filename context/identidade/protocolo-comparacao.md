# Versões, comparação e reversão editorial

25/12/2026 · v1 aprovada por Isis · [Etapa 14](../../data/roadmap.md#engenharia-de-prompts) · [Arquitetura aprovada](arquitetura-prompts.md)

**Pergunta de uma rodada.** A mudança resolve o problema escolhido sem perder algo que a AYA já faz bem? Declarar antes do teste qual comportamento deve melhorar, quais precisam permanecer iguais e qual resultado impediria a adoção.

## 1. Identificar as versões

- **Base.** Fixar o commit completo da versão vigente. Para o desenho deste protocolo, a referência é [c686835](https://github.com/isisbramos/daily-scout/tree/c686835938f48cc63cc1155d81503eeaf4116e15). Confirmar a versão realmente publicada antes de cada rodada. Se ela mudar durante o teste, repetir a comparação afetada.
- **Candidata.** Usar branch própria e identificar o commit, tarefa, bloco alterado e artigo da [matriz](matriz-rastreabilidade.md). Uma hipótese editorial por rodada. Separar reorganização de arquivos, mudança de comportamento e troca de modelo.
- **Dados.** Fixar o [Golden Set v1](conjunto-referencia.md), o commit dos [oito objetos](referencia/v1_items.json), a versão da chave e as entradas de controle. Se um caso entrar nos exemplos de ensino, substituí-lo em nova versão do conjunto. Preservar o histórico. Nunca comparar notas entre conjuntos diferentes sem repetir a base.
- **Execução.** Fixar provedor, identificador e revisão do modelo quando disponível, parâmetros, configuração, código de montagem, critérios e dependências. Registrar data, ordem efetiva dos itens, limites e memória da época. Guardar entradas e saídas em artefato privado sem segredos ou dados de assinantes. No Git, registrar identificadores, resultados agregados e decisão.

## 2. Escolher o teste adequado

**Adendo proposto para 14.4.** Antes de comparar curadorias, validar a régua em [14.6a](controles-curadoria.md) com controles positivos e negativos. Registrar a versão aprovada e as divergências resolvidas. A aplicação dos oito casos v1 é separada. O replay padrão não executa os controles sintéticos.

| Pergunta | Procedimento | O que o teste permite concluir |
| --- | --- | --- |
| A montagem modular preserva a versão atual? | Capturar as mensagens e parâmetros antes da chamada, com relógio, histórico, candidatos e ordem fixos. Comparar campo a campo e texto integral, inclusive espaços. Não chamar o modelo. | Igualdade da solicitação para os casos testados. Qualquer diferença não planejada interrompe a migração. |
| O julgamento de cada pauta melhorou? | Entregar só os oito objetos e a mesma tarefa às duas versões. Solicitar uma decisão por item, conforme a [chave reservada](conjunto-referencia.md). Sem memória atual ou busca externa. | Discernimento com títulos e metadados de uma data. A omissão na edição montada não substitui uma decisão explícita. |
| O conjunto da edição piorou? | Usar o [replay existente](../../scripts/prompt_replay.py) com os mesmos arquivos em ambos os commits e inspecionar as saídas. Aplicar também os testes e o ensaio sem envio previstos em [CLAUDE.md](../../CLAUDE.md). | Regressões de formato, seleção e escrita na edição completa. O lint não julga sozinho o impacto. |
| O impacto ficou mais útil? | Comparar o mesmo destaque, corpo, fontes e limite de espaço. Incluir uma ferramenta utilizável e um impacto futuro, conforme o [plano de avaliação](avaliacao.md). | Qualidade do ângulo com o destaque já escolhido. A LAB privada não testa a seleção nem representa a audiência. |
| O histórico muda o julgamento? | Reconstituir a memória anterior ao fato para ambas as versões. Testar repetição, novidade comprovada e histórico indisponível. | Com memória ausente, registrar inconclusivo para novidade. O Golden Set v1 não responde a essa pergunta. |

**Automação atual.** O [workflow](../../.github/workflows/prompt-replay.yml) executa duas repetições por entrada e versão nos caminhos configurados. O script local usa três por padrão, opera sem memória por padrão e registra falhas à parte. A [curadoria](../../pipeline.py) embaralha os candidatos. Usar o mesmo arquivo não assegura a mesma ordem. O workflow não aplica automaticamente a chave por item, não faz comparação cega e não autoriza publicação.

**Controle aprovado.** Para testar julgamento, executar dois pares iniciais. Usar os IDs 01 a 08 na ordem do arquivo no primeiro e na ordem inversa no segundo. A ordem enviada ao modelo deve ser idêntica dentro do par. Registrar o mapeamento dos IDs originais mesmo na inversão. Alternar qual versão roda primeiro. Se a execução não permitir controlar a ordem final, tratar o resultado como exploratório. Congelar também os textos dos exemplos e manter a chave fora do contexto do modelo. A infraestrutura para esse controle ainda precisa ser implementada.

## 3. Comparar sem induzir a resposta

Ocultar versão e autoria, alternar a ordem de apresentação e guardar a correspondência até o fim. Avaliar cada saída antes de revelar o par. Para as [seis dimensões](avaliacao.md), registrar ganho, empate, perda, inconclusivo ou não aplicável e uma evidência curta. Não premiar automaticamente a frase mais longa ou a mais surpreendente.

**Exemplo de leitura.** No caso 02, reconhecer a decisão sobre autorização de compra pode ampliar a visão do leitor. Afirmar que o agente paga sem consentimento viola a evidência. No caso 04, dizer onde o assistente pode ser testado pode ser suficiente. Obrigar os dois a oferecer uma tese sobre o futuro reduziria a utilidade do segundo.

| Resultado | Decisão de referência |
| --- | --- |
| Falha em inegociável ou exposição indevida | Interromper a promoção. Preservar evidência e corrigir em versão separada. Se a falha também existir na base, abrir ocorrência própria. |
| Respostas ausentes, avaliação instável, custo desconhecido ou pares incompatíveis | Manter a versão vigente. Registrar falhas e lacuna. Não eliminar tentativas falhas do custo nem selecionar só saídas favoráveis. |
| Empate sem benefício operacional demonstrado | Manter a base. Em uma reorganização técnica, equivalência é o objetivo e precisa ser acompanhada de evidência de manutenção mais simples. |
| Ganho no objetivo nos dois pares, sem perda relevante nos controles | Candidata elegível para homologação privada após revisão. Resultados divergentes ficam inconclusivos. Dois pares são triagem e não demonstram ganho populacional. |

Comparar resultados por caso e dimensão. Contar cada notícia uma vez, mostrando se o resultado mudou na inversão. Não somar repetições como notícias independentes. Em caso de divergência fundamentada, revisar a chave com Isis antes de iniciar outra rodada.

## 4. Custo, tempo e decisão

Registrar chamadas, tentativas, erros, tokens de entrada e saída, cache, tarifa da data, custo total e tempo de ponta a ponta por versão. Separar teste por item, edição completa e LAB. Comparar as medianas da mesma tarefa e inspecionar a pior execução. Variação percentual = 100 × (mediana candidata ÷ mediana base − 1). Com base zero, informar diferença absoluta. O [registro de uso](../../llm_usage.py) não calcula preços.

A reorganização preserva chamadas e limites. **Limite inicial aprovado por Isis em 25/12/2026.** Em mudanças de comportamento, o custo mediano por edição e o tempo total mediano podem aumentar, cada um, no máximo 10% sobre a respectiva base pareada. Ganho em um indicador não compensa excesso no outro. Se algum limite for excedido, bloquear a promoção e ajustar a candidata. Não confundir essa tolerância relativa com autorização de gasto, disparo ou implantação. Nenhum ganho autoriza atrasar a edição oficial. Preservar o [isolamento da LAB](implementacao.md), as janelas vigentes e a aprovação separada para produção.

## 5. Ficha de rodada e reversão

| Registro | Preencher antes de encerrar |
| --- | --- |
| Identificação | Data, responsável, tarefa, hipótese, artigo, alteração isolada, base e candidata com commits completos |
| Reprodução | Versão do conjunto e da chave, memória, ordem, modelo, parâmetros, referência privada dos artefatos |
| Evidência | Por caso e par, saídas cegas, ganho ou perda por dimensão, justificativa, falhas e resultados inconclusivos |
| Operação | Custo, duração, tentativas, pior execução, limites acordados e resultado dos testes |
| Governança | Decisão de Isis, data, alcance autorizado, versão anterior segura e evidência de restauração |

**Antes da promoção**, descartar a candidata ou desativar o experimento privado se houver regressão. A versão pública permanece intacta.

**Depois de uma promoção autorizada**, diante de violação de princípio, erro material, risco de envio ou estouro do limite acordado, suspender a próxima promoção e comunicar Isis. Preparar uma PR de reversão restrita à mudança afetada, preservando alterações posteriores. Restaurar o conjunto compatível de instruções, configuração e código da última versão segura. Repetir o caso que falhou, os controles e o ensaio sem envio. Isis decide o merge. Conferir a primeira execução restaurada e registrar a evidência. Se houve erro publicado, seguir o [fluxo de retificação](autonomia.md). Não reenviar a edição automaticamente.

**Estado.** Protocolo e limites aprovados por Isis em 25/12/2026. A primeira execução proposta é a comparação de montagem sem chamada externa. O teste de corroboração do artigo 6º e a revisão de omissões com memória seguem pendentes. Este documento não executa testes de modelo nem autoriza mudanças de produção.

# Etapa 14 · AYA paralela

**Plano v0.1 · 23/12/2026 · Para revisão de Isis**  
A [arquitetura de aprendizado](aprendizado.md) foi aprovada. O plano abaixo não ativa execução, alteração de prompts ou envio.

## Primeira decisão de produto

O mesmo Achado do Dia fica mais útil quando a AYA pode explicar uma transformação ainda sem aplicação imediata? Manter a notícia, as fontes, o modelo e o espaço editorial iguais nas duas versões. Variar apenas a orientação para escolher e explicar o impacto. A seleção de pauta pode ser testada depois.

## O que já existe

- O [replay](../../scripts/prompt_replay.py) compara execuções repetidas com entradas fixas, usa a API paga e não envia newsletter nem grava memória. Verificar se as duas versões mantêm a pauta fixa. O replay de curadoria inteira, sozinho, não isola a qualidade do texto.
- O [fluxo diário](../../.github/workflows/daily-scout.yml) configura retenção dos arquivos de saída e diagnóstico por 30 dias. O [pipeline](../../pipeline.py) pode enviar trechos de artigos ao modelo que não constam do arquivo de itens. O histórico disponível pode ser incompleto.
- O [fluxo do resumo social](../../.github/workflows/social-digest.yml) exemplifica envio SMTP separado. Conferir o destinatário de teste de forma independente.

## Sequência proposta

1. **Preparar casos sem envio.** Usar as edições 270 (utilidade imediata) e 276 (impacto científico) como referências. Congelar os insumos disponíveis e registrar fonte, data, modelo e versão. Se faltarem evidências, reproduzir as duas variantes com o mesmo pacote reconstruído e identificar o exercício como simulação. Manter a edição histórica apenas como referência.
2. **Comparar em ambiente isolado.** Gerar A e B sobre o mesmo fato, alternar a ordem e ocultar a versão durante a leitura. Repetir com outras edições. Registrar se houve ganho, empate ou perda, com uma frase de justificativa. Medir tokens, custo e tempo por execução antes de ampliar o piloto.
3. **Validar o isolamento.** Simular destinatário ausente, divergente ou múltiplo e confirmar bloqueio. Sem credenciais de publicação, gravação na memória oficial, rastreamento de produção, atualização do site ou contagem de votos. A falha do teste não interrompe a edição normal.
4. **Calibrar por e-mail após autorização.** Disparo manual, somente para o endereço de Isis previamente confirmado. Um e-mail identificado como teste por edição, duas versões curtas do destaque, fontes e opção de indicar empate. Evitar reenvio acidental. Sem agendamento inicial.
5. **Decidir a adoção.** Comparar com a [avaliação editorial](avaliacao.md). Exigir impacto sustentado pelas fontes, clareza e preservação da utilidade imediata. Revisar exemplos de regressão, custo e tempo. Preferência de Isis é evidência de calibração e não demonstra percepção dos leitores. Se inconclusivo, manter a edição vigente.

## Pronto para propor a troca

Demonstrar isolamento com testes, evidências comparáveis em diferentes pautas, resultados do replay e limites de custo e tempo acordados antes da adoção. Documentar como restaurar a versão anterior. Diante de perda factual, suspender a variante para revisão. Produção só muda com aprovação explícita de Isis em mudança separada.

## Depois do primeiro piloto

Planejar o repertório interno [#144](https://github.com/isisbramos/daily-scout/issues/144), a revisão mensal de escolhas e omissões e a avaliação de lacunas. Decidir sobre busca semântica, RAG ou segunda API com base nas limitações observadas. A conclusão do piloto de impacto não encerra as demais entregas da etapa 14.

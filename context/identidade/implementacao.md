# Etapa 14 · AYA paralela

**v0.5 · 25/12/2026 · Fase A integrada na PR #149. Primeira entrega privada a validar.**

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

**Proposta para revisão de Isis.** Após conferir o primeiro envio privado, produzir uma edição piloto inteira a partir dos candidatos salvos de um dia. Refazer escolha e ordem das notícias, assunto, abertura, destaque e demais seções segundo a identidade aprovada. Usar as mesmas evidências disponíveis e registrar lacunas nos insumos. Preservar o teste isolado como referência. Essa geração integral exige implementação e avaliação próprias. Não há data de envio definida.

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

Planejar o repertório interno [#144](https://github.com/isisbramos/daily-scout/issues/144), a revisão mensal de escolhas e omissões e a avaliação de lacunas. Decidir sobre busca semântica, RAG ou segunda API com base nas limitações observadas. A conclusão do piloto de impacto não encerra as demais entregas da etapa 14.

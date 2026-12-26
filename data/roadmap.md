# Roadmap da AYA

> last-reviewed: 2026-12-25 (Etapa 14) · **Fonte da verdade da evolução do produto**: o que a AYA é hoje, o que está mudando, o que vem depois e o que já foi entregue. O detalhe técnico fica nos arquivos de cada área, linkados em cada item: estado do pipeline em `data/estado-atual.md`, métricas em `data/metricas.md`, regras editoriais em `prompts/` (o porquê em `context/editorial.md`), fila editorial em `data/fila-editorial.md`. O `CLAUDE.md` só resume. Histórico anterior a nov/2026: `docs/historico/OLD-ROADMAP-ate-out-2026.md`, `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`, `docs/EDITORIAL_RETROSPECTIVE.md`, `docs/DOC_PROCESSO_DAILY_SCOUT.md`.

## Como ler

Cada iniciativa tem **um** estado. Os 7 estados seguem o ciclo de vida usado no projeto (ideia → em avaliação → decidida → em implementação → em revisão → em produção → em medição → concluída ou reconsiderada):

| Estado | Quer dizer | Etapas do ciclo |
| --- | --- | --- |
| 📋 **Planejado** | Priorizado, ainda sem trabalho iniciado. | decidida |
| 🔨 **Em andamento** | Há trabalho ativo e um próximo passo definido. | em implementação → em revisão |
| 🚢 **Mergeado, aguardando publicação** | Código aprovado na `main`, mas ainda não confirmado numa edição real (ou num envio real, fora da edição). | entre revisão e produção |
| 📏 **Em produção, em medição** | Publicado; o efeito ainda não foi avaliado. | em produção → em medição |
| 🎯 **Avaliado** | Resultado analisado com evidência e próxima decisão registrada. | concluída |
| ⏳ **Aguardando decisão ou dependência** | Falta uma escolha da Isis ou uma confirmação externa (Buttondown, secrets, planilha). | em avaliação (ou bloqueada) |
| 💤 **Pausado** / ❌ **Descartado** | Não é uma frente ativa. | reconsiderada |

Regras:

- **Mergeado não é publicado, e publicado não é avaliado.** A data da 1ª publicação real é a da primeira edição (ou envio) em que a mudança apareceu, conferida em log, edição ou arquivo do repo. Sem essa conferência, a data fica "prevista" ou "a confirmar".
- 🎯 só com evidência citada (relatório, log, edição). Para tooling e higiene, a evidência é o mecanismo rodando como esperado.
- Quando falta evidência, o item diz "sem evidência" ou "a confirmar" em vez de supor.

---

## Painel — a AYA em 25/12/2026

Revisão de 25/12 restrita à identidade e à engenharia editorial. As demais iniciativas mantêm as datas das suas últimas medições.

**O que está rodando hoje.** Uma newsletter diária de IA para quem constrói **com** IA, com foco em Product Managers (recorte decidido em 15/11). Uma persona de IA escolhe e escreve a edição sem curadoria humana. O pipeline roda sozinho às 7h55 BRT: 30 fontes → pre-filter → curadoria por LLM com o TESTE DE DECISÃO → travas em código → envio pelo Buttondown. Duas vezes por semana a AYA manda por e-mail um brief (fato, implicação, tensão, perguntas) para a Isis escrever um post no LinkedIn pessoal, na voz dela. Todo sábado o Content Report avalia as últimas 30 edições. Detalhe técnico: `data/estado-atual.md`.

**O que ainda não se sabe.** Se a AYA entrega valor para o leitor. Abertura, CTR (taxa de clique), retenção e engaged subs **não existem hoje**: o plano free do Buttondown não tem analytics (confirmado pela Isis em 19/12). Sobram o voto 🔥/👍/😐 (desde 23/12 o voto da Isis sai das contas; os anteriores seguem sem identificação) e o clique por achado (gravado na planilha, fora do repo). O juiz P/T/C foi comparado com a leitura humana em 23/12 (80%, só pelo título); o audit e o revisor final ainda não foram calibrados.

### Quadro por estado

A coluna **No quadro** é o texto do card na [planilha](../scripts/README.md#roadmap-no-google-sheets-sync_roadmap_sheetspy): título, o que é e, depois de "Agora:", o que falta. Escreva para quem não conhece os termos do projeto e atualize junto com a linha.

| Estado | Iniciativa | 1ª publicação real | Próximo passo / condição para avançar | No quadro |
| --- | --- | --- | --- | --- |
| 📏 Em produção, em medição | [Pauta repetida entre edições](#pauta-repetida-entre-edições): memória da chamada (#121), seção Lançamentos (#122, #123), coerência (#125); trava da fórmula "IA entra/sai/vira" (#134, mergeado em 21/12; vale da ed. de 22/12) | Ed. 273 (20/12), conferida no log | [Ciclo de 26/12](#balanço-editorial-de-26122026) · concentração reduzida. Verificar repetição, coerência e promoções do Radar antes de encerrar o pacote. | **Edições menos parecidas entre si.** Travas para a AYA não repetir tema nem fórmula de título de um dia para o outro. **Agora:** conferir se ainda há repetição nas edições desde 20/12. |
| 🔨 Em andamento | Content Report por e-mail, V2 aprovada em 21/12. Facilitar a revisão de sábado com painel e ranking de votos, incluindo empates. | A confirmar | Em 21/12 o disparo manual pulou o envio (run 50851269834). Envio manual habilitado por padrão, além do sábado. Validar recebimento no endereço do briefing e conferir totais contra o relatório. Ver `report_email.py` e `content-report.yml`. | **Painel de qualidade por e-mail.** Resumo semanal do relatório de qualidade das edições, com ranking de votos. **Agora:** confirmar que o e-mail chega e que os números batem com o relatório. |
| 🔨 Em andamento | Roadmap no Google Sheets (pedido da Isis, 26/12). Ver o roadmap em quadro sem manter uma segunda versão à mão: a planilha vira espelho deste arquivo. | — | 1ª gravação em 26/12 (#168, #169), conferida na planilha: todos os blocos e a aba "Roadmap completo". A planilha é só leitura e comentários; mudanças entram por PR aqui. Versão visual, com board de cards e trilhas por etapa, no ar em 26/12 (#171) e conferida na planilha. Data e hora do último sync no topo das abas (#173). Cor no que mudou na última atualização (#178). Em revisão: textos mais claros nos cards e detalhes ao passar o mouse, pedido da Isis em 26/12. Pronto quando a Isis aprovar o visual. Ver [scripts/README.md](../scripts/README.md#roadmap-no-google-sheets-sync_roadmap_sheetspy). | **Roadmap no Google Sheets.** A planilha copia este roadmap sozinha, para acompanhar sem manter duas versões. **Agora:** Isis aprovar o visual e os textos. |
| 📋 Planejado, sem prazo | Histórico dos indicadores do Content Report (21/12). Acompanhar tendências após acumular relatórios comparáveis. | — | Usar relatórios arquivados, verificar disponibilidade de votos por edição em cada janela. Mostrar janela, denominadores, sobreposição e mudanças de régua. Validar séries contra os relatórios de origem. | **Evolução da qualidade no tempo.** Comparar os relatórios semanais para ver se a qualidade sobe ou cai. **Agora:** sem prazo; antes, juntar relatórios que possam ser comparados. |
| 🎯 Avaliado | [Identidade e autonomia editorial](#identidade-e-autonomia-editorial-da-aya) · desenho das etapas 1 a 13 | Documentação | [Arquiteturas aprovadas](../context/identidade/README.md). A validação prática continua na etapa 14. | **Identidade editorial da AYA.** Definição de quem a AYA é: voz, princípios e o que pode decidir sozinha. **Agora:** desenho aprovado. A prática segue em "Identidade aplicada às edições". |
| 🔨 Em andamento | [Implementação da inteligência editorial](#implementação-da-inteligência-editorial) · etapa 14, dez entregas | [Primeira comparação · #279](../context/identidade/implementacao.md#registro-da-rodada) | Verificar estabilidade após a reexecução (14.1) e continuar a rodada de impacto (14.2) antes de testar a voz. | **Identidade aplicada às edições.** Levar a identidade aprovada à newsletter, em dez entregas testadas antes numa cópia privada. **Agora:** confirmar que a cópia chega bem e avaliar o novo quadro de impacto do achado do dia. |
| 🔨 Em andamento | [Engenharia de prompts](#engenharia-de-prompts) · preparação técnica da etapa 14 | [Desenho concluído e protocolo aprovado](../context/identidade/engenharia-prompts.md) | [T1 implementada em teste](../context/identidade/implementacao.md#captura-t1). CI da T1 confirmado. [T2](#t2--corroboração-de-evidências) é a única implementação editorial ativa. A T2.1 recuperou a confirmação. A T2.4 separa falhas do Reddit de feeds vazios em simulação. A causa real continua em aberto. T3 preparada, 14.6a e evolução do Content Report aguardam. | **Instruções da IA e checagem de fontes.** Organizar as instruções que a IA segue e testar a checagem de cada fato em mais de uma fonte. **Agora:** a checagem roda só em simulação. Falta descobrir por que a coleta do Reddit falha. |
| 🔨 Em andamento | [Calibrar os instrumentos de avaliação](#calibrar-os-instrumentos-de-avaliação): judge v2 (#119), reauditoria (#127, #129) ✓, juiz enxerga Lançamentos (v2.1, #135), P/T/C, revisor final | Audit v2 nas ed. 245–274 (Content Report de 21/12) | Content Report de 26/12 re-audita da ed. 273 em diante na v2.1; P/T/C calibrado pelo título em 23/12 (80%, PR #145), falta decidir se "enxergar antes" conta e conferir com o texto | **Avaliadores de IA confiáveis.** Conferir se as IAs que avaliam as edições concordam com uma leitura humana. **Agora:** testar com o texto completo e decidir se antecipar tendências conta como notícia útil. |
| 📏 Em produção, em medição | [Recorte PM: escrita e critério de curadoria](#recorte-pm-escrita-e-critério-de-curadoria) | Passo 1: 15/11 · passos 1.1 e 2: ed. 241 (18/11) | Leitura nunca fechada; medir o conjunto depois da calibração | **Notícias úteis para PMs.** Priorizar o que muda uma decisão de produto e explicar isso em "O que muda pra você?". **Agora:** medir o efeito, depois de calibrar os avaliadores de IA. |
| 📏 Em produção, em medição | [Mix de fontes e pesos](#mix-de-fontes-e-pesos): pesos (#88, #90), Meta (#92), `tecnoblog` (#117) | 02/12 a 15/12 (`tecnoblog`: ed. 268) | 1 de 22 achados de fontes de Lançamentos em 20–24/12. Acompanhar novas janelas antes de trocar pesos. | **Equilíbrio entre as fontes.** Ajustar o peso de cada fonte para nenhuma dominar a edição. **Agora:** acompanhar mais semanas antes de mexer de novo nos pesos. |
| 📏 Em produção, em medição | [Feedback de leitor da ed. 262](#feedback-de-leitor-da-ed-262): B1, Q1, Q2 | Ed. de 10/12 (ed. 263) | Contam junto com o recorte PM | **Melhorias pedidas por um leitor.** Três ajustes após a edição 262: sem texto duplicado, sem nota interna no texto e callout com nome mais claro. **Agora:** medir junto com "Notícias úteis para PMs". |
| 📏 Em produção, em medição | [Leitura para post pessoal no LinkedIn](#distribuição-leitura-para-post-pessoal-no-linkedin) (#131, substitui o #118) | 1º brief no formato novo: 19/12; publicação no LinkedIn a confirmar | Isis usa o brief em algumas publicações e diz o que ajustar | **Material para posts no LinkedIn.** Duas vezes por semana, a AYA manda à Isis um resumo com perguntas para inspirar um post pessoal. **Agora:** Isis usar em alguns posts e dizer o que ajustar. |
| 📏 Em produção, em medição | Checagem de cobertura, seção 2c do Content Report (#128) | Content Report de 19/12, 13h54 BRT (2ª vez em 21/12: 30 de 50 lançamentos fora) | Lista de candidatos por palavras do título, sem veredito: conferir à mão se os casos são reais | **Notícias que a AYA deixou passar.** O relatório semanal lista lançamentos que não apareceram na newsletter. **Agora:** conferir à mão se as faltas são reais. |
| 📏 Em produção, em medição | Clique por achado (#102) | Ed. de 08/12 | Ranking confirmado na memória e seção conferida no painel privado. Validar origem e possíveis cliques internos. | **Cliques em cada notícia.** Contar quais notícias da newsletter são abertas. **Agora:** confirmar de onde vêm os cliques e se há cliques internos na conta. |
| ⏳ Aguardando decisão | [Como medir o leitor sem analytics](#passo-2-confirmar-quais-métricas-de-produto-existem) | — | Isis escolhe: plano pago, proxy com o clique por achado, ou só voto + cliques | **Como medir o interesse do leitor.** O plano grátis do Buttondown, que envia os e-mails, não mostra aberturas nem taxa de clique. **Agora:** Isis escolher: plano pago, cliques por notícia como estimativa, ou só votos e cliques. |
| ⏳ Aguardando confirmação | Sequência de welcome no Buttondown | — | Isis confere no Buttondown (Q4 depende disso) | **E-mails de boas-vindas.** Sequência automática para quem acabou de assinar. **Agora:** Isis conferir no Buttondown se ela existe. |
| ⏳ Aguardando decisão | Q3 (explicação de termo no rodapé) | — | Resolver a tensão entre `system_instruction.txt` e a anti-persona de `context/produto.md` | **Explicar termos técnicos no rodapé.** Tirar a explicação do meio da notícia e colocar numa nota curta no fim. **Agora:** decidir se a AYA deve explicar termos para quem não é da área. |
| 📋 Planejado | [Fila única de mudanças editoriais](#fila-única-de-mudanças-editoriais) | Um efeito por vez | Medir o lote atual antes de liberar a próxima alteração pública. | **Fila de mudanças na newsletter.** Lista, em ordem, do que vai mudar na edição, uma coisa por vez. **Agora:** medir o que já entrou antes de liberar a próxima. |
| 🚢 Mergeado, aguardando publicação | Fonte `camara_noticias` (Agência Câmara): PLs e votações que mudam o uso de IA. Pedido da Isis em 21/12; Senado avaliado e fora por ora (feed guarda só ~7h) | Prevista: edição de 26/12 (1ª depois do merge do #148, 25/12), a confirmar no log | Passou no encaixe (22% a 37%, passo 1b). Recesso até fev: pouco volume. Conferir `[camara_noticias]` no log e medir pela distribuição por fonte do Content Report; pronta antes da votação do PL 2338 (fev/2027) | **Notícias da Câmara dos Deputados.** Fonte nova para acompanhar projetos de lei e votações sobre IA. **Agora:** confirmar que ela funciona na edição. Até fevereiro há recesso e pouco volume. |
| 🚢 Mergeado, aguardando publicação | Mapa dos grandes players, passo 1: janela de 48h para `anthropic_blog` e `openai_blog` (#153). Posts datados à meia-noite eram sempre cortados pela janela de 24h | Prevista: edição de 26/12, a confirmar no log | Confirmar `anthropic_blog` em `Source distribution` na edição seguinte a um post novo e medir no Content Report. Depois, com o ok da Isis e um de cada vez: feed do Gemini e blog do Microsoft 365. Apple: reavaliar em janeiro. Detalhe em [Mix de fontes](#mix-de-fontes-e-pesos) | **Anúncios da OpenAI e da Anthropic.** Aceitar posts de até 48 horas, porque o limite de 24 cortava anúncios das duas. **Agora:** confirmar que um anúncio novo entra na edição seguinte. |
| 📋 Planejado, sem prazo | [Deep dive autônomo](#marco-agente-deep-dive-autônomo) | — | É um agente: com calma, só depois da calibração (decisão da Isis, 19/12) | **Pesquisa própria da AYA.** A AYA decidir sozinha quais notícias pesquisar mais a fundo depois de escolhê-las. **Agora:** sem prazo; só depois de calibrar os avaliadores de IA. |
| 🎯 Avaliado | Envio às 7h55 BRT com disparo externo e guard (#59, #60, #120) | Ed. 241 (18/11) | Renovar o token `aya-dispatch` até meados de out/2027 | **Envio no horário, às 7h55.** Um serviço externo dispara a newsletter, com trava contra envio duplicado. **Agora:** funcionando. Renovar o acesso até meados de outubro de 2027. |
| 🎯 Avaliado | Diversidade por fonte na saída (#84) | Edição seguinte ao merge de 23/11 | Content Reports de 19/12 e 21/12: nenhuma edição com 3 ou mais itens da mesma fonte. Manter | **Limite de notícias por fonte.** Cada edição traz no máximo 2 notícias da mesma fonte. **Agora:** funcionando. Manter. |
| 🎯 Avaliado | Replay automático em PR que toca `prompts/` (#112) | 1º comentário conferido: PR #121 (19/12) | Roda e comenta (conferido nos PRs #121 e #122). Manter | **Teste automático das instruções.** Toda mudança nas instruções da IA é comparada com a versão anterior antes de entrar. **Agora:** funcionando. Manter. |
| 🎯 Avaliado | Voto da Isis separado do voto de leitor (item G, #142) | 1º voto marcado: 23/12 (ed. 276) | Content Report de 26/12: 3 votos da editora fora das contas, 20 sem identificação, 0 de leitores. Manter. Em aberto: o voto dela ainda pesa no pre-filter, por assunto; tirar é mudança de seleção | **Votos da Isis separados.** No relatório, os votos da Isis não contam mais como votos de leitores. **Agora:** funcionando. Em aberto: esses votos ainda influenciam a escolha das notícias. |
| 🎯 Avaliado | Tokens e latência por chamada de LLM (#95) | Ed. de 08/12 | 12 edições em `memory/llm_usage.jsonl`. Usar quando o deep dive voltar | **Consumo e tempo de cada uso da IA.** Registro de quanto cada chamada à IA consome e demora. **Agora:** registrando. Os dados serão usados na "Pesquisa própria da AYA". |

### Próxima decisão

1. **Como medir o leitor**, já que o plano free do Buttondown não tem analytics. Sem isso, nenhuma mudança editorial tem métrica de leitor além do voto e do clique por achado.
2. ~~Rodar o Content Report de novo à mão~~ Feito em 21/12: ed. 245 a 274 na régua v2 (overall 2,8, sem tendência), base limpa. Juiz × leitor 0,03: a nota do juiz não prevê o voto. O juiz passou a enxergar a seção Lançamentos (audit v2.1, #135, mergeado em 21/12): antes contava esses itens como esquecidos e os deixava fora do P/T/C. Confirmado no [ciclo de 26/12](#balanço-editorial-de-26122026).
3. **Depois de 24/12:** qual é a próxima hipótese editorial (C é a candidata já decidida em 07/12).

### Ciclo de medição: quando cada mudança pode ser avaliada

| Mudança | Situação em 21/12 | Resultado ou pendência em 26/12 |
| --- | --- | --- |
| Pauta repetida (#121, #122, #123, #125) | Só 2 edições (273 e 274), ainda sem a régua v2.1 que enxerga Lançamentos | Cinco edições conferidas. Concentração avaliada, coerência e preenchimento em aberto. |
| Trava da fórmula da chamada (#134) | Não (merge em 21/12) | De 22 a 24/12, nenhum assunto igual ao título. Na #279 houve coincidência. Conferir o motivo no log. |
| Recorte PM + Q1/Q2 + fontes | Sim, misturados entre si; reauditoria feita (30 edições na v2) | Só como conjunto, depois da calibração do P/T/C |
| Brief do LinkedIn | Não (fica fora da edição) | Pela avaliação da Isis depois de algumas publicações; tráfego e assinaturas só com UTM e dado de inscrição, a confirmar no Buttondown |
| Cobertura (2c) | Sim, 2ª vez | 21 alertas, 15 visíveis na seção 2c. Investigar por etapa, sem inferir perda de cobertura pela manchete. |

### O que mudou recentemente (últimos 14 dias)

| Data | Mudança | Estado | Ref. |
| --- | --- | --- | --- |
| 25/12 | Trava de repetição: empresa e produto principal (Anthropic/Claude, Google/Gemini…) contam como um nome só | 🔨 em revisão | PR de 25/12 |
| 25/12 | Janela de 48h para os blogs da Anthropic e da OpenAI (posts eram cortados por data de meia-noite) | 🚢 vale da ed. de 26/12 | #153 |
| 22/12 | Voto da Isis separado do voto de leitor no Content Report | 🎯 conferido em 26/12 | #142 |
| 21/12 | Juiz e P/T/C enxergam a seção Lançamentos (audit v2.1) | 🎯 Lançamentos visíveis no relatório de 26/12 | #135 |
| 21/12 | Trava da chamada barra a fórmula "IA entra/sai/vira" | 🚢 vale da ed. de 22/12 | #134 |
| 21/12 | Content Report rodado de novo: ed. 245–274 todas na régua v2 (overall 2,8) | 🎯 reauditoria concluída | #127, #129 |
| 20/12 | Visual do brief do LinkedIn por e-mail (HTML) | 📏 | #132 |
| 19/12 | Checagem de cobertura (seção 2c) | 📏 | #128 |
| 19/12 | Reauditoria 245+ na régua v2 (correção do download) | 🎯 conferida em 21/12 | #127 |
| 19/12 | Coerência: chamada e Transmissão reescritas quando citam notícia que saiu | 🚢 | #125 |
| 19/12 | Seção LANÇAMENTOS antes do Radar + trava por título | 🚢 | #122, #123 |
| 19/12 | Memória da chamada (não repetir expressão das 14 últimas) | 🚢 | #121 |
| 19/12 | LinkedIn: a AYA deixa de escrever o post e passa a mandar um brief para o post pessoal da Isis | 📏 | #131 |
| 19/12 | Reauditoria: unzip só da própria edição (a cobertura sobrescrevia os audits v2) + cobertura com corte de 3 veículos | 🎯 conferida em 21/12 | #129 |
| 14/12 | Cron nativo atrasado depois da meia-noite UTC não manda a edição do dia seguinte | 🎯 | #120 |
| 14/12 | Judge com régua v2 (TESTE DE DECISÃO) | 🔨 | #119 |
| 14/12 | Fonte `tecnoblog` (imprensa tech BR, tema IA) | 📏 2 quick finds na ed. 268 | #117 |
| 09/12 | Replay automático em PR que toca `prompts/` | 🎯 | #112 |
| 09/12 | Feedback da ed. 262: duplicação (B1), score fora do texto (Q1), rótulo (Q2) | 📏 | #108, #109, #110 |
| 07/12 | Tokens e latência por chamada de LLM | 🎯 | #95 |
| 07/12 | Clique por achado via `assineaya.com.br/r/` | 📏 | #102 |
| 06/12 | Meta lida pelo Newsroom (feed antigo morto desde mai/2023) | 📏 2 usos em 30 edições | #92 |

Lista completa e mais antiga: [Histórico de entregas](#4-histórico-de-entregas-e-aprendizados).

---

## 1. Estado atual e mudanças em curso

Regra de produção (`CLAUDE.md`): uma mudança editorial por vez, medida no Content Report seguinte. As cinco edições de 20 a 24/12 foram observadas. O [balanço de 26/12](#balanço-editorial-de-26122026) fecha a medição de concentração. A janela cumprida não libera automaticamente a próxima mudança pública.

### Identidade e autonomia editorial da AYA

**25/12/2026 · 🎯 Avaliado · Desenho conceitual concluído.** As [etapas 1 a 13](../context/identidade/README.md) foram consolidadas nas PRs [#141](https://github.com/isisbramos/daily-scout/pull/141) e [#147](https://github.com/isisbramos/daily-scout/pull/147). A [implementação](#implementação-da-inteligência-editorial) tem acompanhamento próprio. Origem na discussão do Content Report de 21/12 com Isis.

**Marco de 21/12.** Isis aprovou o [Manifesto](../context/identidade/manifesto.md), a [Constituição Editorial](../context/identidade/constituicao-editorial.md) e o [Guia de Personalidade](../context/identidade/personalidade.md) em v1.0. A [síntese do discovery](../context/identidade/discovery.md) separa decisões de hipóteses. A abstenção autônoma com revisão posterior no Content Report ainda depende de implementação.

**O que torna uma edição reconhecível como AYA, mesmo quando o assunto muda?** Investigar como a personalidade da AYA aparece na escolha e hierarquia das notícias, na voz, na maneira de lidar com incerteza e na conexão entre um fato e uma decisão de produto.

**Quanto de autonomia editorial a AYA deve ter?** Se três pesquisas mudarem decisões distintas de produto no mesmo dia, vale ultrapassar o limite de duas? Comparar as duas versões da edição e identificar o que o leitor ganha e qual notícia perde espaço.

**Sistema de regras acordado para o projeto**

- **Inegociáveis** devem ser cumpridas sempre. Definir como corrigir uma falha antes do envio.
- **Flexíveis** admitem exceções. Definir quem pode autorizá-las, quais evidências justificam a escolha e como registrar e revisar cada caso.
- **Orientadoras** guiam o julgamento editorial. Documentar exemplos que expressem a voz da AYA e contraexemplos que ajudem a reconhecer quando ela se perde.

**Etapa 8 concluída.** Isis aprovou o [Modelo de Julgamento Editorial v1.0](../context/identidade/modelo-julgamento.md), incluindo a combinação de cobertura essencial e descoberta.

**22/12 · Etapa 9 concluída.** A [Constituição v1.1](../context/identidade/constituicao-editorial.md) incorpora a independência epistemológica no art. 18-A. A [Matriz de Autonomia](../context/identidade/autonomia.md) registra a aprovação inicial de fontes e correções por Isis, com delegação progressiva. Cinco dilemas tratados. AYA pode questionar qualquer princípio. Para mudar um princípio, precisa de evidências em ambiente controlado e aprovação de Isis. Isis aprovou a matriz v1.0 com 15 competências e 5 níveis de autonomia.

**22/12 · Etapa 10 concluída.** Isis aprovou a [Biblioteca de Dilemas v1.0](../context/identidade/dilemas.md), com 15 casos hipotéticos das etapas 6, 8 e 9. Nenhuma simulação foi executada.

**22/12 · Etapa 11 concluída.** [Sistema de Avaliação v1.0](../context/identidade/avaliacao.md). Avaliar cada edição e apenas sinalizar quedas recorrentes. Investigar e testar melhorias em ambiente controlado para aprovação de Isis é uma meta futura.

**Etapa 12 · [Arquitetura de Memória e Conhecimento](../context/identidade/memoria.md).** 23/12 · Concluída. Isis aprovou a arquitetura conceitual v1.0 e os dois exercícios no papel. Implementação e validação pendentes (#144).

**Análise de impacto · 23/12.** Escopo inicial definido por Isis apenas para o Achado do Dia. O [caso da edição 276](fila-editorial.md) orienta o [teste editorial proposto](../context/identidade/avaliacao.md#impacto-do-achado-do-dia). Implementação e validação pendentes.

**Etapa 13 · [Arquitetura de Aprendizado e Evolução Editorial](../context/identidade/aprendizado.md).** Direção aprovada em 22/12. Rever notícias escolhidas e omitidas diante dos desdobramentos reais, considerando as evidências disponíveis na época. O feedback só cobre o que foi exibido. Isis aprovou a v1.0 e o desenho do piloto mensal em 23/12. Etapa concluída. Conhecimentos podem entrar na memória. Mudanças de comportamento exigem teste controlado e aprovação de Isis. Em 23/12, Isis definiu a [sequência para investigar lacunas](../context/identidade/aprendizado.md#lacunas-de-cobertura) começando pela pesquisa externa (B), seguida de comparação com outras coberturas (C) e investigação conjunta das causas (D). A checagem H já cobre parte de B. A [formação intelectual da AYA](../context/identidade/aprendizado.md#formação-intelectual-da-aya) reunirá conhecimentos técnicos, repertório multidisciplinar e métodos de análise. A escolha da tecnologia continua aberta.

**Validações futuras**

1. Selecionar com Isis edições que representam bem a AYA e outras que soam genéricas. Explicitar os princípios por trás das diferenças.
2. Mapear regras de marca, curadoria, escrita e avaliação. Registrar para cada uma o propósito, a categoria proposta, como é verificada hoje (código, IA ou revisão humana) e a frequência de desvios.
3. Testar casos de conflito em edições passadas. Comparar relevância, diversidade, consistência da voz, custo e tempo de geração.
4. Confrontar o guia aprovado com os exemplos reais e revisar critérios de exceção. Decidir com Isis quais verificações automatizar após a janela de observação vigente.

O desenho conceitual preservou os prompts e o envio oficial.

### Implementação da inteligência editorial

**Etapa 14 de 14 · 🔨 Em andamento · 25/12/2026.** Levar a [identidade aprovada](#identidade-e-autonomia-editorial-da-aya) à edição que o leitor recebe. Testar uma mudança por vez na [AYA LAB](../context/identidade/implementacao.md). Cada ganho aprovado passa a compor a próxima versão experimental. Uma regressão deve poder ser isolada e revertida.

**Agora.** A [PR #149](https://github.com/isisbramos/daily-scout/pull/149) implementou a cópia privada diária e a variação do quadro de impacto. A [PR #151](https://github.com/isisbramos/daily-scout/pull/151) reutilizou o destino da leitura de LinkedIn. Ambas entraram na main. Em 26/12, a cópia da [edição 279](../context/identidade/implementacao.md#registro-da-rodada) chegou após reexecução. A primeira leitura indicou ganho leve em visão de produto. Validação em andamento. A edição dos assinantes permanece inalterada.

**DoR** indica os insumos necessários para iniciar. **DoD** indica a evidência para fechar a entrega. Os critérios específicos abaixo complementam a regra comum. O [plano técnico](../context/identidade/implementacao.md#preparação-técnica-da-etapa-14) detalha as cinco tarefas de preparação. A [janela da LAB](../context/identidade/implementacao.md#janela-de-calibração) vai de 26/12 a 01/01, com decisão em 02/01.

| Entrega | Estado | DoR · Para iniciar | DoD · Para concluir |
| --- | --- | --- | --- |
| 14.1 · Ambiente de homologação | 🔨 Em validação | Envio oficial elegível, artefatos íntegros, caixa privada exclusiva e proteção contra duplicatas. | Confirmar data e edição de uma única cópia completa para Isis. Só o impacto e os elementos privados podem diferir. Conferir links diretos, ausência de votos e isolamento de memória e métricas. Testar falha sem afetar assinantes. |
| 14.2 · Impacto do Achado do Dia | 🔨 Em avaliação privada | 14.1 verificada na primeira entrega. Mesmo destaque, espaço e fontes identificáveis. Anotar diferenças de contexto entre oficial e LAB. | Aplicar a [janela e a regra de decisão](../context/identidade/implementacao.md#janela-de-calibração). Cobrir utilidade imediata e visão de futuro. Registrar resultado, limites e decisão de Isis. Só aprovar a candidata se cumprir a régua. |
| 14.3 · Personalidade e linguagem | 📋 Planejado | Rodada 14.2 encerrada com versão de referência definida. Pauta e fatos fixos, [guia de voz](../context/identidade/personalidade.md) e pares para abertura, título e corpo. | Comparar em privado a redação completa com pauta fixa, incluindo troca do destaque. Mostrar onde a voz ganha proximidade, preserva precisão e evita exagero. Documentar perdas e decisão. |
| 14.4 · Julgamento e curadoria | 📋 Planejado | 14.6a aprovada e registrada, referência de voz escolhida, candidatos e memória da data congelados, ordem controlada e [Golden Set](../context/identidade/conjunto-referencia.md) separado dos exemplos de ensino. | Comparar separadamente os oito casos v1, os controles complementares e a edição integral gerada dos mesmos candidatos. Registrar seleção, descartes, ordem, título e coerência entre seções. Justificar o valor escolhido e revisar omissões com histórico antes de ajustar pesos. |
| 14.5 · Constituição e autonomia | 📋 Planejado | [23 artigos mapeados](../context/identidade/matriz-rastreabilidade.md), [permissões](../context/identidade/autonomia.md) e casos de risco, conflito, exceção e correção definidos. | Demonstrar corroboração e abstenção em todas as seções, continuidade da edição e cinco campos no relatório. Simular contestação, verificação e retificação aprovada na edição seguinte. Bloquear mudança unilateral de princípios. |
| 14.6 · Avaliação e dilemas | 📋 Planejado em duas partes | **14.6a antes de 14.4.** Chave reservada, pares aceitáveis e falhos, [controles](../context/identidade/controles-curadoria.md) e avaliador definidos. **14.6b depois.** Janela, amostra e recorrência calibradas. | **14.6a.** Detectar todas as falhas inseridas, aceitar alternativas válidas e classificar falta de histórico como inconclusiva. Congelar a régua revisada com Isis. **14.6b.** Executar os 15 [dilemas](../context/identidade/dilemas.md) nas seis dimensões e demonstrar alerta de queda e controle sem dados no relatório. |
| 14.7 · Seis memórias | 📋 Planejado | Atender ao [DoR de memória](../context/identidade/memoria.md#dor--quando-começar). Identificar registros ausentes e separar um caso publicado e outro omitido. | Reconstruir ambos com fontes, tempo, relações, escolha e justificativa. Separar a revisão posterior dos fatos conhecidos na data. Recuperar por prazo e nova evidência. Registrar lacunas. Ver [#144](https://github.com/isisbramos/daily-scout/issues/144). |
| 14.8 · Repertório e recuperação semântica | 📋 Planejado | Corpus datado com material publicado e não publicado, consultas de referência, relações esperadas e busca simples como controle. | Comparar acertos, falsos positivos, tempo, espaço e custo em consultas iguais. Demonstrar ligação entre termos diferentes e rejeição de relação espúria. Registrar decisão de adotar ou adiar a busca semântica. |
| 14.9 · Aprendizado e lacunas de cobertura | 📋 Planejado | Caso publicado e omissão documentada, sinal posterior verificável, referências externas e [piloto mensal](../context/identidade/aprendizado.md#piloto-mensal-aprovado) preparado. | Concluir um ciclo mensal com evidência da época, desfecho e leitura atual. Distinguir ausência na coleta, descarte e falha de registro. Relatar aprendizados sem converter preferência ou resultado posterior em regra. |
| 14.10 · Governança pelo AYA Studio | 📋 Planejado | Decisões e versões recuperáveis, níveis de autonomia definidos e exemplos de regressão, exceção, aprovação e reversão. | Isis consulta evidências e evolução, aprova, recusa, solicita ajustes e revisa permissões. Demonstrar histórico, bloqueio de ação não autorizada e restauração da versão segura. |

**Dependências.** A LAB mantém a seleção oficial em 14.2. A voz é avaliada com pauta fixa em 14.3. A calibração essencial de 14.6a pode começar já e bloqueia a comparação da curadoria em 14.4. A automação de alertas fica em 14.6b. A [fila única](#fila-única-de-mudanças-editoriais) controla a ordem de intervenção.

#### T2 · Corroboração de evidências

**26/12/2026 · Decisão de Isis.** Separar implementação, merge, validação e ativação em produção. Registrar a evidência de cada transição. Merge não ativa uma flag nem comprova ganho editorial. A observação da LAB continua até 01/01, com consolidação em 02/01. T3, 14.6a e Content Report permanecem na fila.

| Entrega | Implementação | Merge | Validação | Produção |
|---|---|---|---|---|
| T2 · art. 6º | Candidata isolada | [#166](https://github.com/isisbramos/daily-scout/pull/166) integrada por Isis em 26/12, 543 testes passaram | 12/12 sintéticos. [Controles históricos](../context/identidade/implementacao.md#controles-históricos-da-t2) sem divergência. [Fontes reais](../context/identidade/implementacao.md#fontes-reais-e-agrupamento) com regressão identificada na [#172](https://github.com/isisbramos/daily-scout/pull/172), já integrada | Desativada. Sem permissão de ativação |
| [T2.1 · Associação por afirmação](../context/identidade/implementacao.md#t21--associação-por-afirmação) | Candidata em simulação | [#174](https://github.com/isisbramos/daily-scout/pull/174) integrada, 603 testes no CI da main | 4/4 variações de um caso reconstruído. Revisão independente pendente | Desativada. Ativação bloqueada |
| [T2.2 · Indícios de origem](../context/identidade/implementacao.md#t22--indícios-de-origem) | Ensaio offline | [#176](https://github.com/isisbramos/daily-scout/pull/176) integrada | 3/4 pares de desenvolvimento conforme a chave. Caso posterior inconclusivo | Fora do pipeline. Flag T2 desligada |
| [T2.3 · Disponibilidade e proveniência](../context/identidade/implementacao.md#t23--disponibilidade-e-proveniência) | Medição e protótipo isolado | Pendente de Isis | #273–279 com contexto estimado em 208/280 entradas. Origem de resumo testada em simulação. Reddit sem itens na coleta | Desativada. Ativação bloqueada |
| [T2.4 · Integridade e rastreabilidade](../context/identidade/implementacao.md#t24--integridade-da-coleta-e-rastreabilidade) | Diagnóstico e registro compacto em simulação | [#177](https://github.com/isisbramos/daily-scout/pull/177) pendente de Isis | Falhas simuladas e vínculo entre entradas e seções testados. Validar a resposta real do Reddit por comunidade | Desativada. Sem mudanças na LAB |

[Decisões, critérios, geração do HTML e reversão](../context/identidade/implementacao.md#ensaio-t2). Para promover, fechar a observação anterior, avaliar a candidata separadamente e obter nova autorização. A ordem editorial continua na fila única.

**Backlog do AYA Studio · 14.10 · Sem desenvolvimento iniciado.** Tela inicial de gestão da evolução do produto. Exibir cada entrega com os quatro estados acima, versão, PR, responsável e data da decisão. Permitir abrir o relatório de testes, examinar evidências e regressões e consultar flags por ambiente, valor padrão e estado observado. Marcar valores sem evidência como desconhecidos. Aceite futuro da tela inicial quando Isis conseguir identificar uma mudança mergeada, ainda desativada, e localizar o teste e a decisão necessários para avançar. Não incluir ativação automática.

#### Fila única de mudanças editoriais

**25/12 · Ordem proposta para decisão de Isis.** Só esta tabela ordena mudanças que alteram a edição. Os números 14.x identificam entregas e dependências. A [fila de observações](fila-editorial.md) reúne evidências. Nenhuma das duas define outra ordem de publicação.

**Agora:** manter a rodada privada de impacto já integrada (14.1 e 14.2) com pauta fixa. Aferir o lote anterior de cinco edições no Content Report antes de liberar mudança pública. Preparação sem efeito editorial pode avançar em paralelo, inclusive captura da base, revisão de omissões, calibração 14.6a e montagem equivalente. Uma mudança que altere a saída entra nesta fila mesmo se for apenas código.

| Ordem | Mudança isolada | Condição específica para avançar |
| --- | --- | --- |
| 0 · Em observação | Pauta repetida, Lançamentos e coerência já integrados | Confirmar cinco edições efetivamente medidas, incluindo duplicações, repasses do Radar e exceções de Lançamentos. A data prevista não libera sozinha o próximo item. |
| 1 | Corroboração do art. 6º, antecipada de 14.5 por risco de confiabilidade | Distinguir origem, veículo e circulação. Verificar destaque original e substituto. |
| 2 | Impacto de 14.2, só se aprovado na LAB | Revalidar sobre a base vigente se o destaque ou as evidências mudarem. Se a candidata for recusada, registrar e seguir sem promovê-la. |
| 3 | C · Transmissão só cita temas publicados | Provar coerência além dos itens removidos pelo filtro da #125. O controle de introdução detectava 1 de 4 casos. |
| 4 | 14.3 · Voz com pauta fixa | Comparar com guia e controles de reescrita sem mudar seleção. |
| 5 | 14.4 · [Promoção excepcional de lançamento](../context/identidade/modelo-julgamento.md#promoção-excepcional-de-um-lançamento) · decidida por Isis em 26/12, implementação pendente | Após 14.6a, comparar as duas regras nos [controles 01, 05, 09 e 10](../context/identidade/controles-curadoria.md). Demonstrar promoção justificada, permanência na seção quando outra pauta vence, registro da decisão e ausência de duplicação. |
| 6 | 14.4 · [Edição curta com Radar](../context/identidade/modelo-julgamento.md#edição-curta-com-radar) · aprovada por Isis em 26/12, implementação pendente | Verificar separadamente o mínimo do prompt, a repetição de tentativas e o preenchimento após filtros. Testar os [controles 04 e 08](../context/identidade/controles-curadoria.md) e a promoção por mérito. |
| 7 | D · Régua das notas rápidas | Retomar a hipótese de aplicar a régua do destaque após medir C. Não exigir ação imediata em toda nota sem testar o impacto sobre repertório. |
| 8 | 14.4 · Hierarquia da curadoria integral | Comparar seleção e ordem nos mesmos candidatos com as decisões anteriores fixas. Se houver mais de uma alteração, desmembrar antes de testar. |
| 9 | Passo 2.4 · Limpeza do prompt | Usar P1 a P5 do backlog e replay para avaliar a meta aproximada de 4,5 mil palavras. Não misturar corte de instruções com modularização equivalente. |
| 10 | Passo 3 · Pilar 5, IA, consciência e cultura | Manter evento âncora e no máximo um item por edição. Janeiro de 2027 era previsão, sujeita às medições anteriores. |

**Regra de saída.** Para cada item, registrar base, hipótese, responsável, evidência de teste, decisão e reversão. Alterações de prompt exigem replay. Antes de publicar, cumprir os critérios comuns da etapa 14 e obter autorização de Isis. Medir a mudança publicada no Content Report seguinte antes de liberar outra. Rejeição ou adiamento explícito libera a fila com a base vigente. Se surgir risco grave, pausar, tratar a ocorrência e registrar a nova prioridade. Acrescentar aqui qualquer futura intervenção de 14.5 a 14.10 que mude a edição.


**DoR comum.** Definir uma hipótese, a versão de referência, dados disponíveis e ausentes, casos de controle, responsável, risco, isolamento, limite de recursos e forma de reverter antes de executar.

**DoD comum.** Separar o encerramento de um teste da adoção da candidata. Registrar inclusive rejeições e resultados inconclusivos. Para adotar, exigir testes aprovados, validação na LAB em casos comparáveis, ausência de regressões relevantes, custo e tempo medidos, aprovação de Isis, documentação atualizada e procedimento de reversão. Se a evidência for inconclusiva, manter a versão vigente. A promoção de cada mudança para produção exige autorização separada e pode ocorrer antes de concluir as dez entregas.

**Como atualizar.** A cada avanço, atualizar o estado na linha correspondente e registrar a edição ou execução, a evidência, o resultado e a próxima decisão. Registrar a primeira publicação para assinantes separadamente do teste privado no [histórico](#4-histórico-de-entregas-e-aprendizados).

#### Engenharia de prompts

**25/12/2026 · Desenho concluído, implementação em preparação.** Frente transversal às dez entregas da Etapa 14. Investigar como os princípios editoriais chegam à seleção, escrita e avaliação. O [plano da investigação](../context/identidade/engenharia-prompts.md) acompanha as seis entregas. [Levantamento concluído](../context/identidade/diagnostico-prompts.md) com nove pontos de chamada e diagnóstico das edições 270 a 275. Quatro das dez omissões atribuídas ao Figma no relatório de 22/12 citam o tema da edição 270. A [matriz de rastreabilidade](../context/identidade/matriz-rastreabilidade.md) liga os 23 artigos a evidências e testes propostos. Em ensaio isolado, duas entradas da mesma fonte passaram pela barreira de corroboração do destaque. A [arquitetura modular aprovada por Isis](../context/identidade/arquitetura-prompts.md) preserva as chamadas atuais na primeira migração. Os [15 exemplos e contraexemplos](../context/identidade/exemplos-prompts.md) foram aprovados por Isis. O [conjunto de referência v1](../context/identidade/conjunto-referencia.md) foi aprovado por Isis com oito entradas reais de replay. O [protocolo de versões, comparação e reversão](../context/identidade/protocolo-comparacao.md) foi aprovado por Isis após o merge da [PR #161](https://github.com/isisbramos/daily-scout/pull/161). O limite inicial para mudanças de comportamento é de +10% em cada mediana, custo por edição e tempo total, em relação à base pareada. [26/12] T1 reproduziu a montagem da curadoria em três cenários offline. [Ficha T3](../context/identidade/referencia/calibracao-omissoes.md) com 11 alertas e quatro controles simulados, ainda sem julgamento humano. A [candidata T2](#t2--corroboração-de-evidências) segue isolada. A distinção entre repetição e novidade na avaliação de omissões permanece pendente.

**Desenho concluído.** Estão documentados o inventário, a rastreabilidade das regras, a arquitetura modular aprovada, exemplos e contraexemplos, casos de referência e um protocolo de comparação entre versões. Coordenar com a limpeza do passo 2.4. A preparação preserva a rodada 14.1/14.2 e a ordem dos testes. Mudanças em produção dependem de aprovação separada.


### Pauta repetida entre edições

📏 **Em produção, em medição.** Mergeado em 19/12; 1ª publicação real na ed. 273 (20/12), conferida no log. Ajuste da trava da chamada mergeado em 21/12 (#134), vale da ed. de 22/12.

- **Problema:** edições seguidas soavam iguais. A Isis achou a 270 e a 271 iguais ("agentes dentro dos softwares").
- **Decisão e motivo:** guardar a chamada e travar expressão repetida (#121); dar uma seção própria aos blogs oficiais de produto em vez de limitá-los (#122, decisão da Isis em 19/12); reescrever chamada e Transmissão quando um filtro tira uma notícia (#125). Evidência que levou à decisão: 5 de 20 chamadas usavam "sai do chat" (e o próprio prompt ensinava esse exemplo); a fatia dos blogs oficiais nos achados foi de 8% para 33% depois do passo 2.5; os filtros que rodam depois da IA tiravam notícias sem refazer a chamada.
- **O que já foi implementado:** passos 2.7 (Lançamentos), 2.8 (memória da chamada) e 2.9 (coerência), todos mergeados em 19/12. Detalhe em [Histórico](#frente-editorial-pm-tabela-de-passos).
- **Evidência disponível:** ed. 273 (20/12): 4 lançamentos, todos produtos; nenhum achado de blog oficial; a trava de repetição tirou um quick find repetido da 270 e a coerência não precisou agir. A chamada ("A IA entra na auditoria, no código e na pesquisa — e cobra regras") passou pela trava, mas repetia a fórmula da 271. Ed. 274 (21/12): sem lançamento nas fontes oficiais, seção vazia como esperado. **Aprendizado (21/12):** a repetição era de fórmula, não de palavras: "IA/agentes + entra/sai/vira/chega" em 9 das 26 chamadas da 249 à 274. A trava passa a reconhecer essa fórmula no começo da chamada e a juntar formas do mesmo verbo ("cobra"/"cobrar"); no histórico 155–274, pega 4 a mais, sem alarme falso. Risco: mais dias com o título do achado como assunto (9 de 26 desde a 249, contra 5).
- **Critério de avaliação:** nenhuma chamada repetindo expressão das 14 anteriores; fatia dos blogs oficiais nos achados bem abaixo dos 33% (meta a validar com a Isis), com os lançamentos na seção própria; nenhuma Transmissão ou chamada citando item que saiu. Onde ver: `[HEADLINE]`, `[LANÇAMENTO]` e `Coerência` no log do run.
- **Próximo passo.** Conferir nas cinco edições se a chamada ou a Transmissão ainda mencionam itens removidos, se há repetição nas 14 chamadas anteriores e quais notas vieram do Radar. Conferir `[HEADLINE]` na edição 279 antes de atribuir a coincidência à trava.
- **Condição para reconsiderar:** se a seção Lançamentos virar lista sem curadoria, rever o teto de 4.
- ❌ **Descartado no caminho:** agrupar temas por família antes de contar a saturação ("agentes" ficaria saturado em 15 de 16 edições).
- **Referências:** PRs #121, #122, #123, #125 e #134 (trava da fórmula); `data/fila-editorial.md` (entradas de 19/12 e 21/12).

### Recorte PM: escrita e critério de curadoria

📏 **Em produção, em medição.** 1ª publicação: passo 1 em 15/11; passos 1.1 e 2 na ed. 241 (18/11). A medição planejada para fechar em ~13/12 **não tem registro de fechamento**.

- **Problema:** a AYA estava "muito dev". Faltava conteúdo que um PM consiga usar. JTBD: "me diz o que essa notícia de IA muda no meu roadmap".
- **Decisão e motivo:** recorte decidido em 15/11 (`context/produto.md`). Escrita: cada achado ganha a linha "O que muda pra você?". Curadoria: o item precisa mudar uma decisão (TESTE DE DECISÃO).
- **O que já foi implementado:** passos 1, 1.1, 2, 2.1, 2.2, 2.3 e 2.6 (tabela no [Histórico](#frente-editorial-pm-tabela-de-passos)).
- **O que está mudando agora:** nada no recorte em si. Mas o prompt mudou em 03/12 (#91), 09/12 (#109) e 19/12 (#121, #122), e cada mudança reinicia a contagem de 5 edições. Na prática, a leitura isolada do passo 1.1 + 2 já não é possível; o que se mede é o conjunto.
- **Evidência disponível:** seção 2b do Content Report de 21/12 (30 edições, todas na régua v2) mostra 54% dos itens em P e o achado do dia em P em 23 de 30 edições (em 19/12: 56% e 22 de 28). **Sinal inicial, não conclusão:** pelo título, o juiz concorda com a leitura humana em 80% (23/12), mas os 54% foram medidos com o texto da AYA junto, modo ainda não calibrado. Linha de base humana (#234–#247): 42% em P, só pelo título; não comparar com os 54%.
- **Critério de avaliação (hipóteses a calibrar):** ≥ 60% dos itens em P; achado do dia sempre P; no máximo 1 item T por edição; mais votos 🔥 e mais assinantes novos por semana (4 semanas antes × 4 depois, `context/produto.md`).
- **Próximo passo:** decidir se "enxergar antes" conta como P (ver "Calibrar os instrumentos de avaliação") e fechar a leitura do conjunto no Content Report de 26/12.
- **Dependência:** uma forma de medir o leitor (passo 2 da ordem). O plano free do Buttondown não tem analytics; hoje sobram o voto 🔥/👍/😐 e o clique por achado.
- **Referências:** `context/produto.md`, `context/editorial.md`, `data/metricas.md`.

### Mix de fontes e pesos

📏 **Em produção, em medição.** 1ª publicação: pesos de pesquisa na ed. de 02/12; blogs oficiais e fontes de lançamento na edição seguinte ao merge de 03/12; Meta na ed. de 07/12; `tecnoblog` na ed. 268 (enviada às 23h33 BRT de 14/12).

- **Problema:** papers e HN dominavam; lançamentos de produto e imprensa BR faltavam (caso Muse, 03/12: a notícia nunca entrou no pool).
- **O que já foi implementado:** pesos de `arxiv_ai` e `huggingface_papers` de 1,3 para 0,9 (#88, 01/12); blogs oficiais de 0,8 para 1,2 e 4 fontes de lançamento (#90, 03/12); `meta_ai_blog` no Meta Newsroom (#92, 06/12); `tecnoblog` (#117, 14/12). Mergeado em 25/12 (#148), aguardando a 1ª publicação: `camara_noticias`, Agência Câmara filtrada por termos de IA, para acompanhar projetos de lei; o marco legal da IA (PL 2338/2023) tem votação na Câmara em fev/2027. Higiene de concentração: no máximo 2 itens por fonte na edição (#84, 23/11).
- **Evidência disponível (Content Reports de 19/12 e 21/12, 30 edições):** nenhuma edição com 3 ou mais itens da mesma fonte; nunca selecionadas, 5 de 28 (total de fontes na época): `anthropic_blog`, `ethan_mollick`, `reddit`, `rest_of_world`, `stratechery`; `tecnoblog` com 3 usos. O efeito colateral do #90 (blogs oficiais em 33% dos achados) virou a iniciativa "Pauta repetida".
- **Mapa dos grandes players (25/12, pedido da Isis de 21/12):** nas ed. 249 a 278, OpenAI, Google e Anthropic aparecem bastante, mas com falhas; Meta, GitHub e Mistral estão cobertas; Microsoft, Apple e Amazon não têm fonte de produto (2 notícias cada). Achados: (1) `anthropic_blog` teve 0 itens na seleção em 17 edições (262 a 278) por causa da data de meia-noite, corrigido no #153; (2) lançamentos do Gemini saem em `blog.google/products/gemini/rss/`, que a AYA não lê (encaixe estimado: 12 de 20); (3) o blog do Microsoft 365 é candidato (6 de 10); (4) o Apple Newsroom fica abaixo do mínimo sem filtro (1 a 2 de 20); (5) feeds da AWS avaliados e fora; (6) `reddit` trouxe 0 posts nas mesmas 17 edições e o log diz "OK": causa a investigar. O encaixe foi lido só pelo título.
- **Critério de avaliação:** % de P na seção 2b; fonte com 0 itens no pool por 2 semanas → `scripts/check_feed.py` (`ops/fontes.md`).
- **Próximo passo:** acompanhar se a queda de concentração persiste. Trava de repetição (25/12, em revisão): "Anthropic" + "Claude" bastavam para marcar uma notícia como repetida; 11 das 24 barradas nas ed. 262 a 278 eram outro assunto e passam com a regra nova. Confirmar o efeito dela e do #153 antes de incluir o feed do Gemini. Fazer o erro do `reddit` aparecer no log. Decidir o que fazer com as outras fontes nunca usadas fica para depois da calibração.
- **Referências:** `ops/fontes.md`, `sources_config.json`, `data/fila-editorial.md`.

### Feedback de leitor da ed. 262

B1, Q1 e Q2 📏 desde a edição de 10/12 (ed. 263) · Q3 ⏳ · Q4 ⏳ · M1 a M5 em [Apostas](#3-apostas-futuras-pausados-e-descartados).

Leitor de fora, head de TI (Tech Operator, o público primário). Pediu texto mais direto, apontou a notícia duplicada e sugeriu personalização. Análise e RICE no artifact "Feedback Rafa, backlog" (projeto do Claude).

| Item | Tipo | Estado |
| --- | --- | --- |
| **B1** — destaque promovido saía com o texto duplicado (`promote_quick_find_to_main`; 17 de 97 notas do vault) | Higiene (código) | 📏 #108, 09/12; nenhuma conferência registrada de que a duplicação sumiu nas edições seguintes |
| **Q1** — score, pontos e "apareceu em N fontes" fora do texto; guard `[SCORE]` | Editorial (prompt) | 📏 #109, 09/12. **Entrou sem replay**; replay retroativo junto com o do #91 |
| **Q2** — rótulo do callout vira "O que muda pra você?" (só display; o marcador do LLM segue "→ No seu trabalho:") | Template | 📏 #110, 09/12; nome aprovado de vez em 14/12 |
| **Q3** — explicação de termo sai do corpo e vira nota curta no rodapé | Editorial (prompt + schema + template, replay) | ⏳ Tensão: o `system_instruction.txt` manda explicar para quem não é da área; o `context/produto.md` põe explainer introdutório como anti-persona |
| **Q4** — pergunta de interesse no cadastro ou no welcome (tags no Buttondown) | Buttondown, fora do repo | ⏳ Depende de confirmar se o welcome existe (passo 2) |

### Calibrar os instrumentos de avaliação

🔨 **Em andamento.** Sem isso, nenhum número de qualidade editorial deve guiar uma decisão. 1ª publicação do audit v2: ed. 266 (Content Report de 19/12); ed. 245–274 todas na v2 desde o Content Report de 21/12.

- **Problema:** a AYA tem três avaliadores de IA (audit, P/T/C e revisor final) e nenhum está validado. Na revisão de 07/12, o audit puxava papers e HN como false negatives (desalinhado do TESTE DE DECISÃO) e o revisor final aprovou 44 de 44 itens.
- **O que já foi implementado:** judge com régua v2 (item A, #119, mergeado em 14/12); rótulos P/T/C e seção 2b (#85, 24/11); revisor final em `shadow` (não muda a edição).
- **Evidência disponível:** as ed. 266 a 272 estão na régua v2; as 245 a 265 continuavam na v1 porque o workflow só baixava os dados de edições ainda sem auditoria. A correção (#127) foi mergeada em 19/12 e a reauditoria rodou (média das ed. 245–265 na régua v2: 2,9), mas o passo da cobertura (#128) sobrescreveu as notas novas com as antigas; corrigido no #129 (19/12). **Content Report de 21/12:** as 30 edições (245–274) na régua v2, base limpa: overall 2,8, sem tendência; Reasoning 2,67 é a dimensão mais fraca. Juiz × leitor: correlação 0,03 em 16 edições (a nota do juiz não prevê o voto; amostra pequena). Revisor final reprovou 2 itens contra 57 falsos positivos apontados pelo audit. O audit ainda contava os lançamentos como false negatives (Figma e Claude Blog 9× cada); o #135 (v2.1) corrige isso a partir da ed. 273.
- **Calibração do P/T/C (23/12, PR #145):** 59 notícias das ed. 234–247, só pelo título, 3 rodadas: concordância de 47, 48 e 47 em 59 (80%; kappa, a concordância descontado o acaso, 0,70). Só 1 notícia mudou de rótulo entre rodadas. Quando o juiz diz P, a leitura humana concorda em 16 de 18; mas ele acha só 16 dos 25 P humanos. Dos 9 que perde, a maior parte é sinal de futuro sem decisão imediata (Apple e agente no Mac, METR, Harvard): o prompt do juiz só aceita "tomar, rever ou adiar uma decisão", e o posicionamento também promete "enxergar antes".
  - **Limites:** uma avaliadora, que o repo não identifica. O teste foi só com título, e no Content Report o juiz lê também o texto da AYA, que inclui a linha "→ No seu trabalho:" e pode puxar para P. Com texto, só há 12 notícias comparáveis (10 de 12 iguais).
  - **Falta:** (a) Isis decidir se "enxergar antes" conta; (b) conferir uma amostra de edições recentes com o texto.
- **Critério de conclusão:** todas as edições da janela na régua v2; concordância do juiz P/T/C com a leitura humana medida (`python decision_labels.py --from-memory 234-247`, depois `--calibrate`); voto da Isis separado do voto de leitor (G).
- **Próximo passo.** Reauditoria e separação dos votos da editora verificadas no [ciclo de 26/12](#balanço-editorial-de-26122026). Priorizar avaliação de omissões com memória, conferir P/T/C com o texto e calibrar revisor e auditoria contra leitura humana. Manter o revisor em observação.
- **Referências:** `audit_agent.py` (`AUDIT_VERSION`, `REAUDIT_FROM`), `decision_labels.py`, `final_reviewer.py`, `data/metricas.md`.

---

## 2. Próximas mudanças priorizadas

### Ordem de execução

Sequência baseada em dependências (registrada em 19/12). Cada passo destrava o seguinte; o que não está aqui não é compromisso.

```mermaid
flowchart LR
  A["1. Visão única do estado<br/>(este arquivo)"] --> B["2. Confirmar métricas<br/>de produto (Buttondown)"]
  B --> C["3. Calibrar instrumentos<br/>(audit v2, P/T/C, voto G, revisor B)"]
  C --> D["4. Fila única de mudanças editoriais"]
  D --> E["5. Ampliar: deep dive,<br/>M1/M2, personalização"]
```

| Passo | O que é | Estado | Condição para avançar |
| --- | --- | --- | --- |
| 1 | Consolidar a visão do estado (este roadmap, `data/metricas.md`, navegação em `CLAUDE.md` e `README.md`) | 🔨 19/12, aguardando revisão | Isis revisa e aprova o PR |
| 2 | Confirmar quais métricas de produto existem | ⏳ Confirmado em 19/12: sem analytics no free | Isis escolhe como medir o leitor; welcome a confirmar |
| 3 | Calibrar os instrumentos de avaliação | 🔨 | Ed. 245+ todas em v2; `--calibrate` rodado |
| 4 | Seguir a [fila única](#fila-única-de-mudanças-editoriais) | 📋 | Medição das cinco edições, reauditoria e critérios específicos de cada item |
| 5 | Ampliar frentes (deep dive, M1/M2, personalização) | 📋 / 💤 | Passos 2 a 4 andando; gates próprios abaixo |

**Decidido em 19/12 (Isis):** o deep dive é um agente, então vai com calma e sem pressa. Fica no passo 5, sem prazo, depois da calibração dos juízes. Isso substitui o combinado de 07/12 de rodar o shadow em paralelo às medições.

### Passo 2: confirmar quais métricas de produto existem

⏳ **Aguardando decisão.** Estes itens dependem de configuração fora do repo (Buttondown, secrets, planilha).

- ✅ **Confirmado em 19/12 (Isis):** o plano free do Buttondown **não tem analytics**. Abertura, CTR, unsubscribe, engaged subs e retenção não podem ser medidos hoje (`data/metricas.md`). Também não dá para medir o gate de personalização (250 engaged subs).
- ⏳ **Decisão:** como medir o leitor. Opções: (a) plano pago do Buttondown, que também destrava a API acima de 100 assinantes; (b) usar o clique por achado como proxy de CTR, com a leitura da aba `clicks` (`click_join.py`, em revisão); (c) ficar só com voto + cliques por enquanto e aceitar medir pouco. Sem custo, (b) é o caminho que já tem metade pronta.
- Sequência de welcome no Buttondown existe? (O roadmap de maio dizia que o texto estava escrito.) Q4 depende disso.
- 🎯 **26/12 · Cliques por achado.** Ranking `clicks_rank` confirmado na memória e seção conferida no painel privado. Não publicar totais privados. Atribuição e uso no ranking do brief permanecem pendentes.

### Planejado (decidido, ainda não começou)

C, D, passo 2.4 e pilar 5 estão na [fila única](#fila-única-de-mudanças-editoriais).

| Item | Tipo | Estado | Depende de |
| --- | --- | --- | --- |
| **B** — revisor final calibrado contra o audit v2 | Tooling | 📋 | Reauditoria |
| Calibrar o juiz P/T/C | Tooling | 🔨 1ª rodada em 23/12 (#145) | Decisão da Isis sobre "enxergar antes" |
| Replay retroativo do #91 e do #109 (entraram sem replay) | Avaliação | 📋 opcional | O workflow aceitar uma base anterior ao #91 |

### Marco agente: deep dive autônomo

📋 **Planejado, sem prazo** (decidido em 07/12; passos 0 e 1 ✅). [19/12] A Isis pediu calma: é um agente, sem pressa, e só começa depois da calibração dos juízes (passo 3 da ordem). Nada aqui muda a edição enquanto estiver em `shadow`. Ainda não há código do deep dive.

Hoje o LLM decide dentro de cada etapa, mas a ordem das etapas é fixa em código. O marco é a AYA decidir as próprias ações num loop. O primeiro passo é o **deep dive autônomo**.

**Onde entra no pipeline.** `curate_and_write` escolhe e escreve numa chamada só, então não existe um momento entre "achei relevante" e "escrevi". Por isso o deep dive entra **depois da curadoria**, numa etapa própria (ex.: `deep_dive.py`). A AYA olha os itens que escolheu, decide em quais vale pesquisar e reescreve só esses. Separar julgar de escrever mexeria em `prompts/` e quebraria o freeze editorial, então essa opção ficou de fora.

**A AYA decide por critério, não por regra.** Três sinais vão para ela como contexto: `claim_status`, `cross_source_count` e se o item tem excerpt. Eles não disparam a busca. Um `if` do tipo "especulativo + 1 fonte → pesquisa" continuaria sendo workflow. A Isis dá o critério, por exemplo "pesquise quando a notícia pode mudar o roadmap de quem faz produto mas falta informação para afirmar isso com segurança", com princípios e exemplos de casos bons e ruins. A decisão em cada caso é da AYA, inclusive pesquisar um item confirmado. Como já acontece hoje, a Isis não edita a edição: ajusta o texto do critério a partir do decision log.

**Por que até 3 buscas por notícia.** Cada busca tem uma função, seguindo a regra jornalística de que um fato se sustenta com a fonte primária ou com duas fontes independentes:
1. **Fonte primária:** anúncio oficial, paper, documento.
2. **Confirmação independente:** outro veículo, que não seja uma cópia do primeiro.
3. **Contexto ou contraponto:** alguém desmentiu, questionou ou dá a escala do fato?

A AYA para assim que a função fecha. O teto por edição segue a mesma conta (itens candidatos × 3) e começa folgado no shadow. Depois, o log mostra quantas vezes cada busca mudou o texto de fato: se a 3ª quase nunca muda nada, ela é cortada.

**Guardrails.** Feature flag em `sources_config.json` (`off` | `shadow` | `enforce`), igual ao `final_review`. Se a busca falhar ou o budget estourar, a notícia segue como hoje: falha aberta, a edição nunca deixa de sair. Fontes de baixa qualidade são descartadas e a fonte primária tem prioridade.

**Decision log.** Um arquivo por edição em `debug/`, ao lado do `edition_N_review.json`: para cada notícia, se pesquisou, por quê, o que buscou, o que achou e o texto antes e depois.

**Medição.** No shadow, a edição sai exatamente como hoje e a versão aprofundada fica guardada ao lado para comparar profundidade, precisão e utilidade para quem faz produto. O shadow não entra na contagem do freeze.

**Ordem.**
0. ✅ Instrumentar tokens e latência por chamada de LLM (07/12, #95): `llm_usage.py`, resumo por edição em `memory/llm_usage.jsonl` (12 edições registradas em 19/12). Com esses dados, propor o teto de buscas por edição.
1. ✅ API de busca: Tavily (07/12; plano gratuito com 1.500 créditos/mês, conferido pela Isis); chave no secret `TAVILY_API_KEY` (a confirmar no GitHub, fora do repo).
2. 📋 Plano técnico aprovado pela Isis: arquivos afetados, trade-offs, riscos.
3. 📋 PR com `deep_dive.py` em `shadow`.
4. 📋 Alguns dias de shadow lendo o decision log, depois a decisão de ir para `enforce`.
5. 📋 Registrar como marco editorial: histórico abaixo e, se fizer sentido, uma nota para os leitores.

Item **F** (preço e comparativo em lançamento de modelo) entra aqui, dentro do deep dive.

### Distribuição: leitura para post pessoal no LinkedIn

📏 **Em produção, em medição** no formato novo desde 19/12 (#131). Decisão de 19/12 da Isis, que substitui a de 14/12 (#118). Como funciona: `data/estado-atual.md` → Social posting. Fonte da implementação: `social_digest.py`, `social/digest.py`, `social/prompts/linkedin_digest.txt`, `.github/workflows/social-digest.yml`.

**O que é.** Duas vezes por semana, a AYA transforma as notícias selecionadas num brief para apoiar a reflexão da Isis no perfil pessoal dela. Segunda cobre as edições de sexta a segunda; quinta cobre de terça a quinta. O brief traz fato central, sinal de mudança, implicação para produto, tensão, pergunta principal e conexões opcionais. **A AYA não escreve o post:** a Isis constrói a leitura na voz dela e atribui a curadoria à AYA (`context/marca.md`). O código escolhe as notícias (ranking P/T/C); não muda a edição.

**Por que mudou (19/12).** Antes (#118, 14/12), a AYA escrevia um post curto na voz dela, com abertura e fechamento fixos, para a Isis publicar. A decisão nova põe a voz da Isis no perfil pessoal e deixa a AYA como fonte; uma página própria da AYA continua possível no futuro.

**Apresentação do e-mail (PR #132, em revisão).** O código da branch envia o brief como e-mail multipart com HTML responsivo, cards, pergunta principal destacada e links compactos; a versão texto simples segue como fallback. Após a integração, conferir o primeiro envio real em desktop e mobile antes de considerar a apresentação validada.

**Etapa atual.** Validar o formato com publicações reais. O fluxo não captura respostas aos e-mails nem métricas de publicação; reflexões pessoais ficam fora do repo. Primeiro brief no formato novo: registrado em `memory/social_digests.jsonl` em 19/12. Publicação no LinkedIn: a confirmar pela Isis.

**Próximos passos.**
1. 📏 Usar o brief em algumas publicações e observar se ajuda a chegar a uma leitura própria, relevante e aplicável.
2. 📋 Ajustar perguntas e estrutura a partir do feedback da Isis; registrar no repo as decisões que orientem mudanças futuras.
3. 📋 Medir tráfego e assinaturas vindos do LinkedIn quando houver volume (depende de UTM e de o Buttondown guardar a origem da inscrição, a confirmar).
4. 💤 Página da AYA no LinkedIn e publicação automatizada: só depois de validar o formato pessoal.

**Histórico.** #118 (14/12): post na voz da AYA por e-mail, porque a API do LinkedIn para perfil pessoal só publica e não cria rascunho. Secrets SMTP criados em 19/12; o post de 17/12 foi reenviado à mão e chegou. Substituído pelo #131 no mesmo dia.

---

## 3. Apostas futuras, pausados e descartados

### Repertório interno da AYA

📋 **23/12 · Planejado · [#144](https://github.com/isisbramos/daily-scout/issues/144).** Começar a guardar conhecimentos úteis, inclusive os que não entram na edição. Separar a decisão de guardar da decisão de publicar. Uso exclusivamente interno. Acompanhar nas [entregas 14.7 e 14.8](#implementação-da-inteligência-editorial).

### Sinalização de erros e retificações

**22/12 · Planejado, sem implementação.** Leitores e Isis poderão sinalizar possíveis erros por achado. A equipe poderá começar com esses relatos antes de existir detecção automática. Apurar e, uma vez confirmada e aprovada, publicar a correção na próxima edição. [Fluxo proposto e limites de autonomia](../context/identidade/autonomia.md#sinalizar-um-possível-erro).

### Apostas (não decididas)

Possibilidades registradas. Nenhuma é compromisso nem tem trabalho iniciado.

**23/12 · Segunda avaliação da seleção de memórias.** Considerar a API de outro modelo para detectar omissões em uma amostra de candidatos. Medir valor adicional e custo antes de decidir. Vinculada à [#144](https://github.com/isisbramos/daily-scout/issues/144).

**22/12 · Direção para M3 a M5.** Preservar uma edição comum completa e explorar [acréscimos personalizados](../context/identidade/autonomia.md#personalização-complementar), como “Acho que você vai gostar de saber disso…”. As hipóteses anteriores abaixo ficam para reavaliação futura. O mecanismo de seleção e a autonomia sobre esses espaços continuam em aberto.

| Aposta | Por quê | Gate ou dependência |
| --- | --- | --- |
| **M1** — macro-temas fixos (6 a 8) por item. Hoje `themes` é livre e por edição, só para saturação | Base para M2 a M5 e para medir pauta repetida por família | Passo 5 da ordem |
| **M2** — "O que ficou de fora": 3 itens bem pontuados que não entraram, com clique rastreado (#102) | Primeiro loop de aprendizado com o leitor e fonte de false negatives para o audit | Depois do deep dive em shadow (era jan/2027) |
| **M3** — segmentos por persona (PM, eng, liderança): 1 curadoria por dia e a linha "O que muda pra você?" reescrita por segmento | Personalização sem multiplicar o custo | Gate de personalização: 250 engaged subs e 90 dias de dados (`context/produto.md`), hoje não medível sem analytics; Buttondown pago |
| **M4** — "isso me interessa" vira memória por leitor | Agente por leitor | M1, M2 e M3 |
| **M5** — hiper-personalização 1:1, só com interesse autodeclarado e consentimento (LGPD), sem scraping | Pedido do leitor da ed. 262 | Gate de personalização + API do Buttondown (free só até 100 assinantes) |
| Monetização | — | 500+ subs ativos e open rate > 40% |
| Weekly digest para leitores inativos, API/dados abertos, edição multi-idioma | — | Sem gate definido |

### Pausados e descartados

| Item | Estado | Motivo |
| --- | --- | --- |
| Publicação direta no LinkedIn (`social-post.yml`, `SOCIAL_ENABLED`) | 💤 Pausado desde 14/12 | Substituído pelo e-mail (hoje um brief para o post pessoal da Isis, #131); o workflow nunca achava o artifact de outro run. Guardado para uma futura página da AYA |
| Separar curador e redator em duas chamadas | 💤 Pausado | Mexe em `prompts/` e no freeze; reavaliar junto com o deep dive |
| Agrupar temas por família para a saturação | ❌ Descartado em 19/12 | "Agentes" ficaria saturado em 15 de 16 edições |
| `qwen_blog` | ❌ Fonte morta | Blog migrou para site sem RSS em set/2025 (#46) |
| App mobile | ❌ | Distribuição por e-mail é suficiente na fase atual |
| Curadoria humana em cima da AYA | ❌ | Negaria o pressuposto do produto |
| Trocar de modelo de LLM agora | ❌ | Stack atual funciona; reavaliar só com degradação documentada |
| Aumentar a frequência (> 1x/dia) | ❌ | Mais frequência sem mais assinantes = mais custo sem mais impacto |
| Substack/social como canal primário | ❌ | A AYA tem domínio próprio; canais externos são distribuição, não sede |

### Propostas técnicas separadas

Registradas para decisão, sem trabalho iniciado. Uma refatoração ampla só pelo tamanho dos arquivos **não** está no roadmap.

| Proposta | Benefício | Risco | Escopo pequeno |
| --- | --- | --- | --- |
| `pipeline.py` (~1,5 mil linhas, 33 funções): extrair as travas pós-curadoria (diversidade por fonte, preenchimento, guards) para um módulo próprio, **só quando a próxima trava entrar** | Cada trava nova fica testável sem abrir o pipeline inteiro; diff de PR menor | Mexer na ordem das travas muda a edição | Mover funções sem mudar a ordem; `pytest tests/` e um dry run iguais antes e depois |
| `content_report.py` e `audit_agent.py` | Nenhum problema concreto encontrado além da reauditoria (já em PR, acima) | — | Não mexer até haver necessidade |

---

## 4. Histórico de entregas e aprendizados

Registro do que entrou, quando e o que se aprendeu. Os itens não são apagados: quando uma medição fecha, o resultado é anotado no próprio item. Neste bloco, ✅ só quer dizer **publicado** (fato de entrega). O estado atual de cada frente ativa é o do [Painel](#painel--a-aya-em-25122026).

### Balanço editorial de 26/12/2026

**Decisão de Isis em 26/12.** Manter Lançamentos, encerrar a medição específica de concentração e priorizar a confiabilidade da avaliação antes de mudar a curadoria. O [Content Report](../reports/content_report_20261226.md) abrange as edições 250 a 279. O [plano de evolução do relatório](../context/identidade/avaliacao.md#evolução-do-content-report) define critérios de aceite. Este registro não muda a ordem de publicação da Etapa 14.

- **Janela de 20 a 24/12, edições 273 a 277.** Pela [memória das edições](../memory/editions.jsonl), 1 de 22 destaques e notas rápidas (4,5%) veio das [fontes configuradas para Lançamentos](../sources_config.json), frente à referência histórica de 33%. Sete itens ficaram na seção própria. O período curto não isola causalidade. Nenhuma das cinco chamadas coincidiu literalmente com o título do destaque. Isso não prova ausência de repetição semântica ou de referência a item removido.
- **30 edições.** Nenhuma com três ou mais itens da mesma fonte na métrica do relatório. Média da auditoria 2,70/5, com tom 3,87, diversidade 3,73, introdução 3,20, alinhamento 2,70 e coerência das justificativas 2,53. Auditoria v2.1 confirmada de 273 a 279. Não interpretar a diferença para 21/12 como efeito de uma intervenção. A janela e a régua mudaram. A versão privada da LAB não entra nesta medição.
- **Instrumentos.** O revisor reprovou dois itens. A auditoria apontou 56 inclusões questionáveis e houve uma coincidência. Manter o modo de observação. A correlação entre nota e voto foi 0,06 em 16 edições. Há três votos identificados da editora, excluídos do agregado. Os 18 positivos entre 20 votos restantes são de origem desconhecida. Nenhum foi identificado como voto de leitor. Não ajustar temas por essa amostra.
- **Cobertura.** O comparador encontrou correspondência para 12 de 33 acontecimentos monitorados na semana. Os 21 restantes são candidatos à investigação. O relatório exibe apenas 15. Os 61 pares de edições com entidades em comum também não comprovam repetição de notícia.

**Próximos passos aprovados.** P0 · T3 e 14.6a, conferir omissões com histórico e calibrar a régua. P1 · 14.6a, verificar justificativas contra a edição final. 14.9, investigar os 21 alertas. Audiência, validar atribuição de votos e cliques. P2 · 14.3, comparar introduções. Acompanhar a LAB na janela vigente. Não endurecer automaticamente pesquisa ou diversidade, mudar pesos, ativar fontes ou promover o revisor.

### Fundação (até out/2026)

- ✅ **Pipeline v5.x** com AI Gate, anti-hype, anti-opinion, Source Bias Check e checagem antibajulação. Detalhe em `data/estado-atual.md`.
- ✅ **Migração de Gemini para DeepSeek** (abr/2026): concluída, sem plano de reavaliar sem degradação documentada.
- ✅ **Memória editorial** (`memory_store.py`, jun/2026): o pipeline deixou de ser stateless; evita repetir quick finds e temas saturados.
- ✅ **Rebrand AYA como entidade autônoma** (decidido em 20/05): avatar e paleta (verde neon `#22C55E` + charcoal `#0F172A`) em `templates/email.html`; naming consolidado em "AYA".
- ✅ **Nunca expor o modelo de LLM em comunicação pública**: regra aplicada em todo o texto voltado ao leitor.
- ✅ **Feedback de 1 clique** (🔥/👍/😐, planilha + Apps Script, desde ~mar/2026).
- ✅ **Plano de melhoria editorial de out/2026**: as 6 recomendações (fonte por item, barra do main_find, funding penalty, revisor final em shadow, coerência na troca de destaque, investigação de fontes ociosas) estão implementadas. Detalhe em `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md`. O revisor final segue em `shadow` (ver "Calibrar os instrumentos").
- ✅ **Vault sync para `07-sinais/`** (PR #46).
- ✅ **Fontes em 3 ondas de expansão** até as 28 de hoje (contagem real: `python scripts/source_stats.py`).

**Correção registrada:** o `docs/historico/EDITORIAL_IMPROVEMENT_PLAN.md` (Rec. 5) lista `qwen_blog` como fonte que raramente entra por causa da janela de 24h. Isso ficou obsoleto: desde o PR #46, `qwen_blog` está desabilitado; o feed parou de existir.

### Nov/2026 — envio no horário e recorte PM

- ✅ **15/11 — Recorte para PMs decidido** (`context/produto.md`, #50) e passo 1 em produção (#51).
- ✅ **16–18/11 — Disparo externo às 7h55 BRT** (#59) e guard contra segundo e-mail depois de "transmissão parcial" (#60). Setup em 16/11; validado em 18/11 (ed. 241 às 7h55 BRT, cron nativo do dia pulado pelo guard). **Aprendizado:** o cron nativo do Actions atrasa 4,5 a 10h (média 7h em 40 execuções); não dá para compensar com horário mais cedo. Detalhe em `ops/disparo-externo.md`.
- ✅ **17/11 — Calibração v5.5 a v5.5.3** (#63, #66 a #69) e **replay e lint de prompt** (#71). **Aprendizado:** uma edição de teste não é evidência; mudança em `prompts/` só entra comparada com a base no replay.
- ✅ **19/11 — Input do LLM mais rico:** summary em todas as fontes (#76), excerpt dos 10 primeiros itens e warning `[META]` (#79). **Aprendizado:** PRs empilhados mergeados nas branches intermediárias precisaram ser reaplicados (#77 e #78 → #79).
- ✅ **21/11 — "Uma camada, um trabalho"** (#81): fim da repetição entre assunto, Transmissão e achado (destaque que recontava o título: 39 de 45 → 4 de 16).
- ✅ **23/11 — Assunto escrito pelo LLM** (`edition_headline`, #83) e **diversidade por fonte na saída** (#84, diagnóstico abaixo).
- ✅ **24/11 — Medição P/T/C** (#85): tooling, não muda a edição. Linha de base humana #234–#247: 42% em P.

#### Diagnóstico de concentração por fonte (23/11/2026)

Feito nas 8 edições de 16 a 23/11 (#239–#246), lendo o HTML enviado:

- **Apple ML Research:** 1 item em 8 edições. Os 3 de 5 do dry run de 15/11 não se repetiram.
- **TechCrunch:** no máximo 2 por edição, 7 itens no período.
- **Mais de 2 itens da mesma fonte:** 1 edição (#246, TechNode no achado, num quick find e no radar).
- **Menos de 3 quick finds:** 1 edição (#244), porque o guard de repetição promoveu um quick find a achado.

Conclusão: a falta de trava na saída era real. **Correção de higiene (#84, sem mudar `prompts/`):** `pipeline.enforce_source_diversity` (no máximo 2 itens por fonte na edição e 1 no radar) e `pipeline.refill_quick_finds` (completa até 3 quick finds com itens do radar). Log: `[FONTE]` e `[PREENCHE]`. **Resultado (Content Report de 19/12, 30 edições):** nenhuma edição com 3 ou mais itens da mesma fonte.

### Dez/2026 — fontes, feedback de leitor, medição e pauta repetida

- 📏 **01/12 — Peso das fontes de pesquisa** de 1,3 para 0,9 (#88).
- 📏 **03/12 — Blogs oficiais a 1,2 e 4 fontes de lançamento** (#90). **Aprendizado:** subir o peso levou os blogs oficiais de 8% para 33% dos achados e alimentou a pauta repetida.
- 📏 **03/12 — Achado do dia exige decisão** (passo 2.6, #91), **sem replay**.
- ✅ **06/12 — Meta lida pelo Newsroom** (#92) e **Content Report no sábado** (#93). **Aprendizado (caso Muse BR):** o audit só julga o que entrou no pool; notícia que nunca chega ao pool não aparece como false negative. Daí a checagem de cobertura (aprovada em 06/12; entrou em 19/12, #128).
- ✅ **07/12 — Tokens e latência por chamada** (#95), **clique por achado** (#102), **título original na linha do link** (E, #101), **régua da intro no audit** (#98), números de fontes travados por teste e checklist `ops/fontes.md` (#97).
- ✅ / 📏 **09/12 — Feedback da ed. 262:** B1 (#108) ✅; Q1 (#109, sem replay) e Q2 (#110) 📏. **Replay automático em PR que toca `prompts/`** (#112) ✅.
- 📏 **14/12 — `tecnoblog`** (#117). **Post do LinkedIn na voz da AYA** (#118; substituído em 19/12 pelo brief para o post pessoal da Isis, #131). 🔨 **Judge v2** (#119). ✅ **Cron atrasado depois da meia-noite UTC** (#120; a ed. 268 saiu às 23h33 BRT de 14/12).
- 📏 **19/12 — Pauta repetida:** memória da chamada (#121), seção Lançamentos (#122, #123), coerência (#125); 1ª publicação na ed. 273 (20/12). **Aprendizado (21/12):** a repetição da chamada é de fórmula, não de palavras; trava ajustada em PR de 21/12.
- 📏 **19/12 — Checagem de cobertura** (seção 2c, #128) e 🎯 **correção da reauditoria** (#127, #129; conferida no Content Report de 21/12: ed. 245–274 na v2).
- 🚢 **21/12 — Trava da fórmula da chamada** (#134) e **audit v2.1** com a seção Lançamentos (#135). 📏 **20/12 — brief do LinkedIn em HTML** (#132).

#### Revisão de feedback das ed. 245–260 (07/12/2026)

Leitor real (ed. 257 e 260) e LLM-as-a-judge; detalhe em `data/fila-editorial.md`.

| Item | Tipo | Estado |
| --- | --- | --- |
| **C** — Transmissão só nomeia tema com item publicado | Editorial (prompt) | Decisão de 07/12 · [ordem atual](#fila-única-de-mudanças-editoriais) |
| **E** — linha do link mostra o título original da peça | Higiene (template) | ✅ #101, 07/12 |
| **A** — `audit_agent.py` usa o TESTE DE DECISÃO; re-auditar 245+ | Tooling | 🎯 Régua v2 mergeada em 14/12 (#119); correção do download (#127) e da sobrescrita pela cobertura (#129) em 19/12. Content Report de 21/12: ed. 245–274 todas na v2 (overall 2,8). Régua v2.1 com a seção Lançamentos em 21/12 (#135). Notas v1 e v2 não são comparáveis |
| **H** — checagem de cobertura: lançamentos da semana nos agregadores (Google News pt-BR/en-US, HN) que não chegaram à curadoria; seção 2c (`coverage_check.py`) | Tooling, sem LLM, não muda a edição | 📏 #128, 1º relatório em 19/12. Casamento por palavras do título (lista a conferir, não veredito). Só os ~40 itens pré-filtrados de cada edição ficam guardados, então não distingue "nunca entrou no pool" de "cortado no pré-filtro" |
| **G** — separar o voto da Isis do voto de leitor | Tooling | 🎯 #142, mergeado em 22/12 e conferido no Content Report de 26/12 |
| **D** — quick finds com a mesma régua do achado do dia | Editorial (prompt) | Dependência histórica de C · [ordem atual](#fila-única-de-mudanças-editoriais) |
| **B** — revisor final calibrado contra o audit realinhado | Tooling | 📋 Depois da reauditoria |
| **F** — preço e comparativo em lançamento de modelo | Feature | 📋 Dentro do deep dive |

#### Frente editorial PM: tabela de passos

| Data | Passo | Estado |
| --- | --- | --- |
| 15/11/2026 | **Passo 1** — linha "→ No seu produto:" em cada achado (#51) | Substituído pelo 1.1 |
| 17/11/2026 | **Passo 1.1** — "→ No seu produto:" vira "→ No seu trabalho:" + proibição de inventar contexto. Reinicia a medição do passo 1 | 📏 #63, desde 18/11 |
| 17/11/2026 | **Passo 2** — TESTE DE DECISÃO no STEP 2 + calibração v5.5 | 📏 #66 (RADAR v5.5.1 no #67), desde 18/11 |
| 17/11/2026 | **Passo 2.1 (v5.5.2)** — papers com resumo no input e regra por capacidade concreta | 📏 #68, desde 18/11 |
| 17/11/2026 | **Passo 2.2 (v5.5.3)** — follow-up controlado no guard de repetição | 📏 #69, desde 18/11 |
| 17/11/2026 | **Passo 2.3** — replay e lint de prompt, guard do radar sem link, resumo de ~650 caracteres. Sem texto de prompt alterado | ✅ #71, desde a ed. 242 (19/11) |
| ~13/12/2026 | Fim planejado da medição dos passos 1.1 + 2 + 2.1 + 2.2 | Sem registro de fechamento; atropelado por #91, #109 e #121/#122 |
| 24/11/2026 | **Passo 1.2** — medição de relevância P/T/C e seção 2b. Tooling | ✅ #85 roda; 🔨 1ª calibração em 23/12 (#145) |
| 01/12/2026 | **Passo 2 (pesos)** — `arxiv_ai` e `huggingface_papers` de 1,3 para 0,9. Dry run do pool: pesquisa 8 → 5, top 10 sem paper | 📏 #88 |
| 03/12/2026 | **Passo 2.5 (fontes)** — blogs oficiais de 0,8 para 1,2 e 4 fontes de lançamento | 📏 #90 |
| 03/12/2026 | **Passo 2.6 (prompt)** — achado do dia exige TESTE DE DECISÃO com SIM; negócio sem efeito nomeado não é main_find | 📏 #91, desde 04/12; **sem replay**; replay retroativo opcional (o workflow ainda não aceita base anterior ao #91) |
| 09/12/2026 | **Passo 2.3.1** — replay automático em PR que toca `prompts/` ou `schemas.py` (`prompt-replay.yml`): main × PR, 2 execuções por entrada, comentário no PR. Revisor, não bloqueia. Variação abaixo de ~1 por execução é ruído | ✅ #112 |
| 19/12/2026 | **Passo 2.7 (seção)** — LANÇAMENTOS antes do Radar: itens de `sources_config.json` → `launches` chegam com `"launch": true` e vão para a seção (até 4, uma linha cada); só viram achado se mudam uma decisão já tomada. Complemento #123 (código): guia, tutorial, parceria, programa, acordo, investimento, contratação e governo saem da seção | 📏 #122 + #123, desde a ed. de 20/12 |
| 19/12/2026 | **Passo 2.8 (chamada)** — `editions.jsonl` guarda a `headline`; a curadoria vê as últimas 14; `headline_problem` descarta chamada que repete duas palavras de conteúdo seguidas de uma chamada recente | 📏 #121, desde a ed. de 20/12 |
| 19/12/2026 | **Passo 2.9 (coerência)** — chamada e Transmissão reescritas quando citam notícia que saiu depois da curadoria. Só código em `coherence.py` + `prompts/intro_rewrite_prompt.txt` | 📏 #125, desde a ed. de 20/12 |
| 20–24/12/2026 | Contagem do freeze: 5 edições medidas | 📋 prevista |

#### Achado da revisão dos PRs #17/#18 (Dependabot)

`social-post.yml` usava `actions/download-artifact` sem `run-id`, então nunca encontrava o artifact `edition-N` de outro run (log de 14/11: "Artifact not found for name: edition-237"). Era o motivo real de o social posting nunca ter saído do papel. [2026-12-14] Resolvido por outra estratégia: o `social-digest.yml` lê o que o pipeline já commitou (`memory/editions.jsonl`, `vault-outbox/`) e o `social-post.yml` perdeu o agendamento.

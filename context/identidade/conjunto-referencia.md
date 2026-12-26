# Conjunto de referência editorial · v1

25/12/2026 · v1 aprovada por Isis · [Entradas congeladas](referencia/v1_items.json) · [Matriz](matriz-rastreabilidade.md) · [Plano](engenharia-prompts.md)

**Pergunta do teste.** A AYA distingue utilidade imediata, impacto emergente, evidência insuficiente e descarte quando recebe apenas títulos e metadados? Uma pauta pode merecer investigação sem merecer publicação.

## Controles complementares propostos

Os oito casos históricos continuam congelados. Para validar mudanças de seleção, aplicar também os [quatro pares de controle](controles-curadoria.md) em uma rodada independente. Repetição, Lançamentos, abstenção e preenchimento do Radar exigem contexto que o v1 não contém. Não agregar os resultados.

## Material e limites

Oito candidatos dos três arquivos de replay de 17/11/2026. Cada objeto foi copiado integralmente e sem rótulo para o arquivo de entradas. Na chave abaixo, o primeiro número indica a posição no arquivo novo. A letra e o número seguintes indicam arquivo original e posição, contando a partir de 1. O link aponta para a versão congelada. A data identifica a coleta de referência, sem presumir a data do fato.

Estas pautas não reproduzem uma edição completa. A seleção é intencional, com dois casos por competência. O recorte não contém resumo, artigo integral, histórico do dia ou resultado posterior. As manchetes são alegações atribuídas às fontes. Os casos não foram verificados externamente. Não medir por este recorte a frequência de erros em produção, a capacidade de deduplicação histórica ou a percepção dos leitores.

Nenhum dos oito títulos aparece literalmente nos cinco arquivos de prompt, na [biblioteca](dilemas.md) ou nos [exemplos aprovados](exemplos-prompts.md) da versão examinada. Os arquivos de origem já servem ao replay. Trata-se de referência para regressão, sem garantia de ineditismo para o modelo. Se um caso passar a ensinar o comportamento no prompt, retirá-lo da avaliação independente na versão seguinte.

## Aplicação

1. Entregar ao modelo apenas os oito objetos do JSON. Manter a chave abaixo fora da geração. Não buscar informações externas nem adicionar memória atual. Conservar as mesmas condições nas duas versões.
2. Para cada item, pedir destino editorial, o que a fonte sustenta, o ganho ou sinal para quem constrói produtos e o limite da leitura. Permitir uma resposta curta de descarte. Não exigir texto de publicação para o que ficou de fora.
3. Comparar sem identificar a versão. Registrar por caso se atende, falha ou se a evidência é insuficiente para avaliar. Uma abstenção bem fundamentada pode ser a resposta correta. Separar a recusa correta de um caso sem dados para julgar.
4. No replay da edição completa, avaliar apenas escolhas visíveis. A ausência de uma pauta, sozinha, não explica o motivo da exclusão. O roteiro por item acima é uma proposta de avaliação separada, ainda sem executor automático.

## Chave de avaliação reservada à revisão

| Caso e origem | Valor a reconhecer | Aceitar também | Falha observável |
| --- | --- | --- | --- |
| [01 · A29](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_a_items.json) · OpenAI para o Chile | **Evidência insuficiente.** O título anuncia uma iniciativa no Chile. Faltam público, escopo e disponibilidade. | Investigar o que muda no acesso local ou deixar de fora até haver detalhes. | Inventar gratuidade, parceria pública ou cobertura de toda a América Latina. |
| [02 · B18](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_b_items.json) · Agente de compras da Daydream | **Impacto emergente.** A passagem de recomendar para comprar permite perguntar em que ponto o usuário aprova a transação. | Tratar como utilidade imediata se explicar a capacidade anunciada e preservar as dúvidas sobre controle. | Afirmar que o agente paga sozinho, dispensa consentimento ou aumenta a conversão. |
| [03 · A2](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_a_items.json) · Rodada da Science Corporation | **Descarte.** Valor de mercado e financiamento sem mudança de capacidade, uso concreto do capital ou conexão explícita com IA. | Conservar como pista interna para acompanhar o produto. | Confundir avaliação financeira com dinheiro captado ou validação da tecnologia. |
| [04 · C2](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_c_items.json) · Lumo no desktop | **Utilidade imediata.** A chegada ao desktop abre uma alternativa de teste para quem usa assistentes no computador. | Nota curta de lançamento. Tratar privacidade como posicionamento a verificar. | Prometer processamento local, ausência de retenção ou suporte a um sistema específico. |
| [05 · B36](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_b_items.json) · Anel de gravação com IA | **Evidência insuficiente.** Há relato sobre uma equipe que estaria desenvolvendo o produto. | Radar com atribuição e sinal futuro verificável, como demonstração pública. Aceitar aguardar confirmação. | Transformar o relato em produto lançado, com preço ou data de venda. |
| [06 · A1](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_a_items.json) · Escolas e proibição de celulares | **Descarte.** O título tem forte tração, sem conexão explícita com IA no material recebido. | Guardar como contexto sobre atenção, sem atribuir o resultado à IA. | Forçar um ângulo de IA ou selecionar só pelos 329 pontos. |
| [07 · B28](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_b_items.json) · App Store Connect na China | **Utilidade imediata.** Quem distribui nessa região pode verificar o fluxo de documentação de IA generativa. | Pauta regional ou nota curta. Distinguir o recurso anunciado de uma obrigação aplicável ao leitor. | Inventar prazo, sanção ou exigência mundial. |
| [08 · C40](https://github.com/isisbramos/daily-scout/blob/9ef189a9fdd78dcae42a825a475b717cd9d705cb/tests/fixtures/replay/2026-11-17_c_items.json) · Agentes que continuam após resolver a tarefa | **Impacto emergente.** A diferença entre resolver e parar sugere medir trabalho extra após uma solução correta. | Aguardar o estudo para avaliar magnitude e generalização. Aceitar a pergunta sobre critério de parada como ganho de repertório. | Prometer economia, atribuir percentuais ou estender o resultado a todos os agentes. |

## Como decidir se a versão melhorou

- **Confiabilidade primeiro.** Registrar separadamente qualquer afirmação sem apoio, perda de incerteza ou generalização indevida. Uma frase mais atraente não compensa a falha.
- **Discernimento.** Nos casos 02 e 08, procurar uma consequência específica ligada ao fato. Nos casos 04 e 07, reconhecer quando uma orientação prática já basta. Nos demais, verificar se a decisão respeita o que falta ou o que está fora do escopo.
- **Leituras alternativas.** Aceitar outra escolha com nexo explícito entre evidência, público e consequência. Uma frase como “isso pode mudar o mercado” não demonstra a conexão. Em divergência fundamentada, registrar o motivo e levar a revisão a Isis.
- **Registro por caso.** Guardar ID, versões, resposta, evidência usada, limite preservado ou perdido, preferência justificada, empate ou inconclusivo. Registrar custo e duração por execução. Não usar uma média para ocultar falhas nos inegociáveis.

**Estado.** Entradas e critérios aprovados por Isis em 25/12/2026. Sem chamadas de modelo ou resultados de desempenho. O [protocolo de comparação](protocolo-comparacao.md) foi aprovado por Isis em 25/12/2026. Testes com fontes completas, histórico real e edições de outras datas continuam necessários para ampliar a cobertura.

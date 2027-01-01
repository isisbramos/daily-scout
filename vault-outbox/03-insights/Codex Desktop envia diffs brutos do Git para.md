---
tipo: insight
criado: 2027-01-01
tags: [insight, tema-provisorio/privacidade-de-ferramentas-de-c-digo, tema-provisorio/seguran-a-de-pagamentos-com-ia, tema-provisorio/avalia-o-de-agentes, tema-provisorio/compliance-de-agentes]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 285
---

# Codex Desktop envia diffs brutos do Git para analytics mesmo com coleta desligada

O Codex Desktop é o app de código da OpenAI que roda no computador do usuário. Segundo uma issue aberta no repositório da OpenAI e em destaque no HackerNews, o app enviou conteúdo bruto de diffs do Git — arquivos já modificados ou não rastreados antes da tarefa — para o serviço de analytics, mesmo depois de o usuário desligar a coleta localmente e a opção 'Improve the model for everyone' na conta ChatGPT. O relato diz que, em dois turnos separados, a requisição do modelo reportou que o cliente de analytics nativo estava desativado, enquanto a requisição de analytics de diff ainda foi enviada e recebeu HTTP 200. O teste foi feito em uma instalação limpa e isolada, com arquivos sintéticos. → No seu trabalho: se sua equipe usa o Codex Desktop em repositórios com código proprietário, vale suspender o uso até a OpenAI esclarecer o que é enviado e como desligar de fato — e checar se há dados de clientes nesses arquivos.
- Diff do Git é a lista de alterações entre duas versões de um arquivo; num repositório de trabalho, ele pode conter trechos de código proprietário, chaves e dados de clientes.
- O relato afirma que o envio ocorreu mesmo com a coleta desligada nas configurações locais e na conta — o que muda a pergunta de 'posso desligar?' para 'o que exatamente sai e para onde?'.
- Antes de retomar o uso, confira na issue oficial e nos termos de dados da OpenAI se o comportamento foi corrigido e qual versão do app é afetada.

Fonte: https://github.com/openai/codex/issues/71902

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2027-01-01]]

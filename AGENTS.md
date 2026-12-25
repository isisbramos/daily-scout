# AYA | Colaboração entre agentes

Regras de trabalho para Claude, Codex e demais agentes neste repositório. Revisão de 25/12/2026.

Leia [CLAUDE.md](CLAUDE.md) uma vez no início da sessão. Se já veio de lá, siga abaixo. Ele orienta a leitura por assunto e reúne as regras de produção, privacidade e documentação.

## Antes de editar

- [2026-12-25] Confira a versão atual da `main`, as PRs abertas que tocam a tarefa e a ponta da branch de trabalho. Use o GitHub ou atualize as referências locais com `git fetch origin`. Ao retomar uma PR, confira se alguém publicou novos commits desde a última leitura.
- [2026-12-25] Se houver cópia local, confira `git status` e preserve alterações pendentes. Com acesso apenas ao GitHub, informe que mudanças locais de outros agentes ficam fora da consulta.
- [2026-12-25] Comece cada frente independente em uma branch própria a partir da `main` atualizada. Para continuar trabalho existente, use a branch da PR correspondente. Diferencie o que já entrou na `main`, o que está em revisão e o que está em produção.

## Ao trabalhar em paralelo

- [2026-12-25] Compare os arquivos da tarefa com os das PRs abertas. Se houver sobreposição, delimite as seções de cada frente. Se dois agentes precisarem editar o mesmo trecho, combine quem fará a integração e prossiga nas partes independentes.
- [2026-12-25] Em documentos compartilhados, releia a versão remota antes de gravar e aplique uma alteração pontual. Preserve decisões, métricas, pendências e histórico das outras frentes. Confira também atualizações automáticas, como as do Content Report.
- [2026-12-25] Atualize [roadmap](data/roadmap.md) quando mudar o andamento do produto, o resumo de `CLAUDE.md` quando mudar o estado descrito ali e [estado atual](data/estado-atual.md) quando mudar a operação do pipeline. Siga o roteamento de documentação de `CLAUDE.md` para os demais casos.

## Antes de publicar ou integrar

- [2026-12-25] Confira novamente a `main` e a branch remota. Se avançaram, revise os novos commits antes de escrever. Use o SHA conferido como condição de gravação quando disponível. Evite sobrescrever arquivos com cópias antigas, fazer push forçado ou descartar alterações locais.
- [2026-12-25] Resolva conflitos na branch da tarefa, trecho a trecho. Preserve as contribuições compatíveis e apresente a Isis as decisões incompatíveis. Confira o diff contra a `main`, os arquivos esperados e os testes aplicáveis definidos em `CLAUDE.md`.
- [2026-12-25] Publique somente com autorização de Isis e use PR. A autorização para abrir uma PR não inclui fazer o merge. Ao encerrar, informe a branch ou PR, o que mudou, o que foi verificado e o que ainda depende de decisão.

# AYA | Colaboração entre agentes

Como Claude, ChatGPT e outros agentes trabalham juntos neste repositório. Contexto, mapa de arquivos e regras de produção: [CLAUDE.md](CLAUDE.md).

**Princípio:** cada informação tem uma única fonte da verdade. Os demais documentos apontam para ela, sem reproduzi-la.

## Antes de editar

- Parta da `main` atualizada e confira os PRs abertos.
- Trabalhe em uma branch própria. Para continuar um trabalho, use a branch do PR dele.
- Confira `git status` e preserve alterações pendentes. Se não tiver acesso à cópia local, avise.

## Em paralelo

- Só um agente por vez edita `CLAUDE.md` e `data/roadmap.md`. Se um PR aberto já mexe neles, combine a ordem com a Isis.
- Preserve as alterações das outras frentes, inclusive as automáticas.

## Antes de integrar

- Sincronize com a `main` e resolva conflitos na branch, trecho a trecho. Leve à Isis o que for incompatível.
- Não faça push forçado nem sobrescreva com cópia antiga.
- O merge é exclusivo da Isis.

---
tipo: insight
criado: 2027-01-02
tags: [insight, tema-provisorio/agentes-de-ia, tema-provisorio/benchmarks-de-agentes, tema-provisorio/gera-o-3d, tema-provisorio/desligamento-de-modelos]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 286
---

# Microsoft apresenta TRELLIS.3, modelo que gera e edita geometria 3D por região

O TRELLIS.3 é um modelo da Microsoft para gerar e editar geometria 3D; quem trouxe o destaque foi o Hacker News. A proposta é dividir o espaço 3D em blocos de 16³ voxels e deixar o modelo escrever só na região escolhida, com condições opcionais de alinhamento e continuidade de superfície. Na prática, um agente pode inspecionar o resultado, decidir o que mudar e chamar o modelo de novo para editar só aquele pedaço — o mesmo conjunto de pesos serve para rascunhar uma forma inteira ou refinar detalhes. → No seu trabalho: se sua equipe produz assets 3D para produto, marketing ou prototipagem, vale testar se a edição por região reduz o retrabalho manual — e conferir licença e disponibilidade antes de adotar.
- TRELLIS.3 é um modelo de geração 3D da Microsoft; a página do projeto descreve um fluxo em que criadores ou agentes inspecionam cada resultado antes de escolher onde trabalhar em seguida.
- A edição por região (blocos de 16³ voxels) permite gerar uma forma inteira, editar um pedaço, refinar detalhes ou criar uma peça separada com o mesmo modelo — útil para quem precisa iterar em assets 3D sem refazer tudo.
- Antes de colocar no fluxo de produção, confira na página oficial a licença de uso, os requisitos de hardware e se há versão disponível para teste.

Fonte: https://microsoft.github.io/TRELLIS.3/

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2027-01-02]]

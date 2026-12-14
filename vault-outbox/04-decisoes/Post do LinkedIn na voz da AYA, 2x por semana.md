---
tipo: decisao
criado: 2026-12-14
tags: [decisao, distribuicao]
temas: [Product Thinking]
projetos: [AYA]
---

# Post do LinkedIn na voz da AYA, 2x por semana

Contexto: o pipeline tinha uma peça de post social que publicava direto no perfil pessoal, todo dia, e nunca funcionou. A ideia era ter, depois de cada edição, um post pronto para o LinkedIn, de preferência como rascunho.

Alternativas avaliadas: (A) e-mail com o post pronto; (B) rascunho numa ferramenta de agendamento com API (Typefully); (C) publicar direto pela API do LinkedIn; (D) Buffer. A API do LinkedIn não cria rascunho para perfil pessoal, só publica, e o token vence a cada 60 dias.

Decisão (14/12/2026):
- A voz é sempre da AYA; o post nunca se passa pela fundadora.
- Duas vezes por semana: segunda cobre de sexta a segunda; quinta cobre de terça a quinta.
- O post é uma vitrine das notícias de IA mais importantes para PMs: curto, informa por cima e convida a assinar.
- Abertura fixa com data e público; convite final que promete uma resposta prática de uma edição; fechamento fixo sobre a AYA.
- O código escolhe as notícias (ranking por rótulo de decisão P/T/C); o LLM só escreve.
- Agora: e-mail (A) e a Isis publica. Meta: a AYA publicar sozinha, numa página dela.

Consequência: workflow separado (`social-digest.yml`), que não muda a edição. PR #118.

---
**Temas:** [[Product Thinking]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-14]]

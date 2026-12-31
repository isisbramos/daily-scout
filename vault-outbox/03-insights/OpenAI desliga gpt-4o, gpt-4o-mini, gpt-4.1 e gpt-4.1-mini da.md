---
tipo: insight
criado: 2026-12-31
tags: [insight, tema-provisorio/deprecia-o-de-modelos, tema-provisorio/privacidade-em-assistentes, tema-provisorio/voz-em-tempo-real, tema-provisorio/destila-o-de-modelos]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 284
---

# OpenAI desliga gpt-4o, gpt-4o-mini, gpt-4.1 e gpt-4.1-mini da API em 14/01/2027

A página oficial de desligamentos da OpenAI lista quatro modelos da família GPT-4 com data de encerramento na API: 14 de janeiro de 2027, ou seja, duas semanas a partir de hoje. O substituto recomendado no mesmo aviso é o gpt-6-luna, um modelo de geração posterior da própria OpenAI. GPT-4o e GPT-4.1 são modelos de linguagem usados por aplicações via API — é por eles que passam muitos fluxos de atendimento, classificação e geração de texto em produção. → No seu trabalho: se algum produto ou automação da sua equipe chama esses modelos por API, a migração precisa acontecer antes de 14/01 — confira no aviso oficial o substituto e teste o gpt-6-luna nos seus prompts reais antes de trocar.
- GPT-4o, GPT-4o-mini, GPT-4.1 e GPT-4.1-mini são modelos da OpenAI acessados por API — não é o app do ChatGPT, é o que roda por trás de integrações e produtos.
- O aviso oficial indica o gpt-6-luna como substituto recomendado para os quatro; vale comparar custo e qualidade nos seus casos de uso antes de trocar em produção.
- Desligamento de modelo em API quebra integração sem aviso no meio do fluxo: quem não migrar antes da data vê chamadas falharem.

Fonte: https://developers.openai.com/api/docs/deprecations?shutdown=2027-01-14

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-31]]

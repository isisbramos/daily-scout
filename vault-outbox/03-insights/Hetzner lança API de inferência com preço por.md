---
tipo: insight
criado: 2026-12-01
tags: [insight, tema-provisorio/fornecedor-de-infer-ncia, tema-provisorio/modelos-abertos, tema-provisorio/controle-de-exporta-o, tema-provisorio/seguran-a-de-ia]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 254
---

# Hetzner lança API de inferência com preço por token e sem guardar histórico

A Hetzner é a provedora de servidores e cloud alemã conhecida por preços baixos em infraestrutura. Segundo o HackerNews, ela abriu uma API de inferência de modelos de linguagem com cobrança por milhão de tokens de entrada e de saída, e a página do produto afirma que históricos de chat e saídas geradas não são armazenados nem usados para treino. A interface é compatível com o formato da OpenAI e da Anthropic, o que permite apontar projetos existentes para ela sem reescrever código. Os modelos rodam em data centers próprios da empresa, com a empresa citando conformidade com GDPR e certificação ISO 27001, e o usuário pode definir um teto de gasto. → No seu trabalho: se o custo de API de LLM pesa no orçamento ou se o jurídico trava o envio de dados para fora, vale rodar uma comparação de preço e de termos de retenção contra o fornecedor atual antes da próxima renovação.
- Hetzner é uma provedora de infraestrutura europeia; a API é uma porta de entrada para modelos de linguagem hospedados por ela, não um modelo próprio.
- Compatibilidade com os formatos da OpenAI e da Anthropic significa que trocar de fornecedor pode ser uma mudança de endpoint e de chave, não de código.
- Confira na página oficial quais modelos estão disponíveis, o preço por milhão de tokens e o limite de uso — esses números definem se a troca compensa.

Fonte: https://www.hetzner.com/ai/inference-api/

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-01]]

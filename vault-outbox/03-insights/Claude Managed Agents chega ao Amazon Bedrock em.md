---
tipo: insight
criado: 2026-12-05
tags: [insight, tema-provisorio/agentes-de-ia-em-produ-o, tema-provisorio/seguran-a-de-c-digo-gerado-por-ia, tema-provisorio/privacidade-e-dados-de-usu-rios, tema-provisorio/precifica-o-de-ia-para-organiza-es]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 258
---

# Claude Managed Agents chega ao Amazon Bedrock em preview público

O Claude Managed Agents é o conjunto de APIs da Anthropic para construir e operar agentes de IA de longa duração — com o mecanismo de execução, controles de segurança e infraestrutura já montados. A novidade é que ele passa a rodar dentro do Amazon Bedrock, a plataforma de modelos da AWS, em preview público. Na prática, prompts, saídas, memória do agente e histórico de sessão ficam dentro da AWS, e as ferramentas que o agente usa para rodar código ficam na conta AWS do próprio cliente. A Anthropic diz que a operação é feita pela AWS, com criptografia em repouso, políticas IAM e CloudTrail incluídos — os mesmos controles que times de segurança e compliance já usam para aprovar serviços na nuvem.
- Bedrock é a camada da AWS onde empresas já rodam modelos de terceiros sob suas próprias políticas de acesso; levar os agentes para lá evita abrir um fornecedor novo no processo de aprovação.
- Para quem usa Claude no trabalho, o ponto prático é que agentes de longa duração — os que rodam tarefas em vários sistemas ao longo do dia — passam a caber no mesmo guarda-chuva de governança da nuvem.
- Antes de adotar, confira no anúncio oficial preço, limites de uso do preview e se a região da AWS que você usa está coberta.

Fonte: https://claude.com/resources/articles/claude-managed-agents-for-amazon-bedrock

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-05]]

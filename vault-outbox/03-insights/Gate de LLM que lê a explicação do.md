---
tipo: insight
criado: 2026-12-21
tags: [insight, tema-provisorio/agentes-de-ia, tema-provisorio/controles-de-exporta-o-de-chips, tema-provisorio/gera-o-de-v-deo, tema-provisorio/ado-o-de-ia-no-consumo]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 274
---

# Gate de LLM que lê a explicação do agente pode repetir o mesmo erro

Times que colocam um segundo LLM (modelo de IA que gera texto) como 'porteiro' antes de um agente executar uma ação — aprovar um reembolso, liberar um acesso — enfrentam uma dúvida de projeto: o porteiro deve ver a justificativa que o agente deu para agir? O experimento pré-registrado, descrito no arXiv, rodou 600 decisões sintéticas de operação (445 corretas, 155 erradas) em duas configurações de gate e três condições, incluindo ação sozinha e ação com a explicação não editada do agente. A hipótese testada é a falha correlacionada: uma justificativa plausível para uma ação errada pode convencer o gate a cometer o mesmo erro. → No seu trabalho: se você já usa ou planeja usar um agente para aprovar reembolsos, acessos ou pagamentos, o desenho do gate importa — vale decidir se ele vê só a ação ou também a justificativa, e testar com casos errados antes de confiar.
- Gate de LLM é um segundo modelo colocado entre o agente e a ação: ele aprova ou bloqueia antes da execução, como um aprovador automático.
- O risco central é a falha correlacionada: se o gate lê a explicação do agente, uma justificativa convincente para uma ação errada pode levar os dois ao mesmo erro.
- Antes de colocar um gate em produção, vale rodar um teste com decisões que você já sabe que estão erradas e comparar as duas configurações — com e sem a explicação do agente.

Fonte: https://arxiv.org/abs/2612.29776

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-21]]

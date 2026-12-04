---
tipo: insight
criado: 2026-12-04
tags: [insight, tema-provisorio/modelos-abertos, tema-provisorio/agentes-de-ia, tema-provisorio/seguran-a-de-c-digo-gerado-por-ia, tema-provisorio/pol-tica-de-pesos-abertos]
temas: [Editorial]
projetos: [AYA]
fonte_edicao: 257
---

# Alibaba abre Qwen4-35B-A3B com entrada multimodal e contexto de 1 milhão de tokens

O Qwen4-35B-A3B é a versão mais recente da família Qwen, da Alibaba, publicada com pesos abertos — ou seja, o arquivo do modelo pode ser baixado e rodado na infraestrutura de quem quiser, sem passar pela API da empresa. O lançamento apareceu com 733 pontos no HackerNews e também foi coberto pelo TechNode e pelo blog do HuggingFace. O nome indica a arquitetura: 35 bilhões de parâmetros no total, dos quais cerca de 3 bilhões são ativados por token — um modelo esparso, feito para gastar menos computação a cada resposta. O contexto de 1 milhão de tokens equivale, grosso modo, a mais de 700 mil palavras lidas de uma vez, e a entrada aceita texto, imagens e vídeo. → No seu trabalho: se sua equipe evita mandar dados para APIs externas, este é um candidato a rodar internamente — vale testar em documentos longos e comparar custo e qualidade com o modelo que você usa hoje antes de decidir.
- Pesos abertos significam que o modelo pode ser executado dentro da sua infraestrutura; o TechNode descreve o Qwen4-35B-A3B como voltado a deploy local, código e tarefas de agente prolongadas.
- Contexto de 1 milhão de tokens muda o fluxo de quem analisa contratos, relatórios ou bases de código inteiras: em vez de fatiar o material em pedaços, dá para enviar tudo de uma vez.
- Antes de adotar, confira na página oficial do modelo requisitos de hardware, licença de uso e limites de contexto efetivos — o número do anúncio nem sempre é o que se obtém na prática.

Fonte: https://huggingface.co/Qwen/Qwen4-35B-A3B

---
**Temas:** [[Editorial]]
**Projeto:** [[AYA]]
**Daily:** [[2026-12-04]]

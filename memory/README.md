# Editorial Memory

Memória editorial da AYA — o que dá à curadoria consciência das edições anteriores.

## `editions.jsonl`

Store append-only (uma edição por linha). Gerado por [`memory_store.py`](../memory_store.py)
ao fim de cada edição **enviada** (dry runs não escrevem aqui). O CI é efêmero, então o
arquivo é **commitado de volta ao repo** pelo workflow [`daily-scout.yml`](../.github/workflows/daily-scout.yml).

Cada registro é um snapshot leve:

```json
{
  "edition": "091",
  "date": "2026-06-22",
  "main_find": { "title": "...", "entities": ["OpenAI", "GPT-5.2"], "claim_status": "confirmado" },
  "quick_finds": [{ "title": "...", "entities": ["Anthropic"] }],
  "themes": ["agentes de código", "regulação UE"],
  "sources_used": ["hackernews", "arxiv"],
  "feedback_score": null
}
```

## Como é usado

No início da curadoria, `load_recent_editions()` lê as últimas ~7 edições e
`format_memory_block()` as injeta no prompt. A AYA usa isso para **evitar repetir**
achados e **conectar desdobramentos** (campo `continuity_note`).

`clicks_rank` só aparece em edição com clique: grupos de notícias do mais para o menos clicado,
sem números (`main`, `q1`, `l1`, `r1`…; empate no mesmo grupo). Preenchido por `click_join.py`.

`feedback_score` fica `null` no envio — reservado para o loop de feedback (🔥/👍/😐)
preencher depois, como base de calibração futura.

## `fallbacks.jsonl`

Marcador append-only dos dias em que saiu o e-mail "transmissão parcial" (`{"edition", "date"}`, nunca o motivo do erro). Escrito por `delivery.send_fallback` e commitado pelo passo "Persist fallback marker" do workflow. O guard do envio (`scripts/edition_guard.py`) lê este arquivo para não mandar a edição completa por cima do parcial. Contexto em [`ops/disparo-externo.md`](../ops/disparo-externo.md). Não é lido pela curadoria.

## `llm_usage.jsonl`

Uso de tokens e latência por edição (passo 0 do marco agente, ver `data/roadmap.md`). Gerado por
[`llm_usage.py`](../llm_usage.py) ao fim de cada edição **enviada** e commitado pelo workflow.
Uma linha por edição: totais e quebra por etapa (`curation`, com cada tentativa de retry;
`final_review`; `coherence`). O detalhe chamada a chamada fica em `debug/edition_N_usage.json`
(artifact do run). Não tem preço em dólar: custo = tokens × preço vigente, conferido na análise.

## `social_digests.jsonl`

Um registro por post do LinkedIn (segunda e quinta), escrito por [`social_digest.py`](../social_digest.py) e commitado pelo workflow [`social-digest.yml`](../.github/workflows/social-digest.yml): data, período, edições, notícias escolhidas (com rótulo P/T/C e pontos), o texto do post e o status (`emailed` | `email_failed`). Serve para não mandar o mesmo post duas vezes no dia e para comparar, depois, o que foi escolhido com o que deu resultado. Guarda só o post, que é público; nunca o e-mail de destino. Não é lido pela curadoria.

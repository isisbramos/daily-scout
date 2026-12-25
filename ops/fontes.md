# Fontes: como adicionar, trocar, desligar e manter

> last-reviewed: 2026-12-07 · Criado depois de dois desvios. O primeiro foi o `meta_ai_blog`: o feed estava morto desde mai/2023 e era injetado como novo todo dia (PR #92). O segundo foi o número de fontes: o README dizia 27, enquanto o site, o about e os docs de `data/` ainda diziam 23.

Uma mudança de fonte só está pronta quando quatro coisas estão em dia: **código**, **números públicos**, **registro** e **medição**. Os testes garantem os números; o resto depende deste checklist.

## Que tipo de mudança é?

| Mudança | Exemplo | Passos |
| --- | --- | --- |
| **Fonte nova** | `tecnoblog` | 1, 1b, 2 a 9 |
| **Trocar o feed** de uma fonte | Meta: `research.facebook.com` → Meta Newsroom | 2, 3, 7, 8, 9 |
| **Desligar** uma fonte | `qwen_blog` (feed sumiu) | 3 (`enabled: false` + motivo e data no `_comment`), 6, 7, 8 |
| **Ajustar parâmetro** (`weight`, `recency_hours`, `limit`, `region`) | blogs oficiais de 0,8 para 1,2 | 3, 7, 8, 9 (e 6, se mexer em `region`) |

Mudança de fonte é **parâmetro**, não prompt: não quebra o freeze editorial. Mesmo assim, segue a regra de uma mudança por vez, medida no Content Report seguinte.

## Checklist

1. **Por quê.** Qual lacuna a fonte fecha? Pode ser um false negative do audit, um lançamento que ficou fora do pool (seção de cobertura do Content Report), uma região sub-representada ou um tipo de item que falta (P/T/C da seção 2b). Escreva uma linha em `data/fila-editorial.md`.
1b. **Encaixe (amostra).** [2026-12-14] Antes de mexer em código, pegue os últimos ~30 itens do feed (ou o que ele tiver) e classifique cada um: está na zona AYA ou não? Zona AYA = lançamento ou mudança que muda uma decisão de quem usa IA no trabalho (o TESTE DE DECISÃO), ou caso de alguém aplicando IA com problema, alavanca e resultado. Tutorial, oferta, opinião solta e notícia sem efeito nomeado ficam fora. **Passa com 20% ou mais na zona AYA.** Abaixo disso, procure um feed mais estreito (categoria ou tema do mesmo site) ou um filtro de keyword (passo 4); se nem assim passar, a fonte não entra. Anote a conta no `_comment` e em `data/fila-editorial.md`. Origem: avaliação do AWS Builder Center (05/12, descartado por ser tutorial demais); primeira aplicação: `tecnoblog` (14/12).
2. **Feed vivo.** Rode `python scripts/check_feed.py <url>`. O resultado precisa ser `OK`. A contagem de 24h, 72h e 7 dias define o `recency_hours`: se quase nada cai em 24h, use 72h ou 168h, como em `claude_blog` e `figma_releases`.
3. **Config.** Crie a entrada em `sources_config.json` com `enabled`, `weight`, `limit`, `rss_url`, `recency_hours` (se for diferente de 24h), `region` (se for fonte fora do eixo US-EU) e um `_comment` com o porquê e a data.
   - `weight`: o intervalo atual vai de 0,7 a 1,2. Fonte primária de lançamento fica em 1,2; firehose genérico com filtro, em 0,8.
   - `region`: confira se o `geographic_max_pct` (0,30) comporta.
4. **Classe.**
   - **RSS simples:** uma linha com `_release_source(...)` em `sources/rss_generic.py`.
   - **RSS que precisa de filtro** (firehose geral): classe própria com `_matches_keywords`, como `AgenciaBrasilSource`.
   - **API que não é RSS:** arquivo novo em `sources/` e `import` em `pipeline.py`.
5. **Teste.** Teste com HTTP mockado, no padrão de `tests/test_release_sources.py`: a fonte registra e lê o feed.
6. **Números públicos.** Rode `python scripts/source_stats.py` e depois `pytest tests/test_docs_sync.py`. O teste aponta arquivo e linha de cada número desatualizado:
   - total de fontes em `README.md`, `CLAUDE.md`, `index.html`, `about/index.html`, `data/estado-atual.md` e `data/roadmap.md`;
   - [2026-12-25] o bloco de estatística "Fontes globais / dia" de `index.html` (número e rótulo em linhas separadas; ficou em 23 de 18/11 a 25/12);
   - "N fora do eixo US-EU" (fontes com `region`) em `index.html` e `about/index.html`. **Atualize também a lista de nomes ao lado do número**, porque o teste só confere o número.

   Há ainda dois pontos que o teste não cobre:
   - **Card no `about/index.html`** ("fontes monitoradas"): toda fonte habilitada aparece em algum card. Fonte nova entra num card existente ou ganha um card próprio.
   - **Snapshots datados** (ex.: `FIELD REPORT #241 · 18/11/2026 · 23 fontes`) são histórico e não mudam.
7. **Validação.** Rode `pytest tests/` e `python scripts/manual_dry_run.py`. No log, a fonte precisa aparecer com itens.
8. **Registro e PR.**
   - Uma linha datada em "Estado em 1 minuto" do `CLAUDE.md`.
   - Em `data/fila-editorial.md`, o que medir.
   - PR com título `feat(fontes): …` ou `fix(fontes): …`. A Isis aprova.
   - No backlog do projeto no Claude, o item de medição.
9. **Medição.** No Content Report seguinte, veja quantos itens da fonte chegaram ao pool e quantos saíram na edição. Se forem zero por 2 semanas, volte ao passo 2.

## Manutenção contínua

- **Toda semana (revisão de sábado):** na distribuição por fonte do Content Report, uma fonte com 0 itens no pool por 2 semanas seguidas → rode `check_feed.py` nela. Assim se pega feed morto antes de ele virar ruído ou silêncio.
- **O número de fontes tem uma fonte da verdade só:** `sources_config.json`. Texto novo que cita "N fontes" precisa ficar num arquivo listado em `LIVE_FILES` de `tests/test_docs_sync.py`. Se o número aparecer num arquivo novo, acrescente o arquivo ali.
- **Fora do repo** (o teste não alcança): as instruções do projeto AYA no Claude e as notas do vault não repetem o número. Em vez disso, apontam para o "Estado em 1 minuto" do `CLAUDE.md`.

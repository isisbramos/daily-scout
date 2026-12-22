# 1-Click Feedback Loop — DEPLOYED
- Sheet ID: 1ToD2eW-owhGsdE0cswVHNGiX8yHJH87Mdtviz-l6kuM
- Apps Script: public web app
- Architecture: email → GitHub Pages → Apps Script → Google Sheets
- Cost: $0

## De quem é o voto (22/12/2026)

O voto da editora não conta como voto de leitor no Content Report, no painel por e-mail e no dashboard.

**Marcar o navegador:** abrir uma vez `https://assineaya.com.br/feedback.html?origem=editora` em cada navegador em que a editora vota (celular e computador contam separado; no celular, abrir a partir do próprio app de e-mail). Na hora do voto a página mostra "voto da editora". Se o aviso não aparecer, o navegador limpou a marca: abrir o link de novo. Para desfazer: `?origem=leitor`.

**Votos antigos:** na planilha, coluna `referrer`, trocar o valor por `editor-manual` ou `leitor-manual`.

| `referrer` na planilha | Contado como |
| --- | --- |
| `editor` ou `editor-manual` | editora |
| `leitor-manual` | leitor |
| outro valor, a partir do primeiro voto `editor` | leitor |
| outro valor, antes disso | sem identificação (continua nas contas) |

O `feedback_score` do `memory/editions.jsonl` segue com todos os votos, porque o `pre_filter.py` usa esse número no peso por assunto. A origem fica em `feedback_by_origin`. Não precisa republicar o Apps Script.

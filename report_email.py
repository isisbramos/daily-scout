"""Painel privado do Content Report. O JSON temporário não entra no git."""
import json
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

from feedback_join import count_origins, score_without_editor
from social.digest import send_email


def snapshot(editions, content, quality, decision, judge, dims, md, filename):
    votes = []
    for ed in editions:
        fb = score_without_editor(ed)
        if not isinstance(fb, dict):
            continue
        counts = [fb.get(key, 0) for key in ("fire", "solid", "meh")]
        if sum(counts):
            votes.append([sum(counts), ed["edition"], ed["date"], counts,
                          (ed.get("main_find") or {}).get("title") or "Sem manchete"])
    return dict(md=md, filename=filename, dates=content["date_range"],
                origins=count_origins(editions), n=len(editions), votes=sorted(votes, reverse=True),
                scores=[[ed, a.get("overall_score")] for ed, a in quality.get("by_edition", [])
                        if a.get("overall_score") in range(1, 6)],
                trend=quality.get("trend"), avg=quality.get("overall_avg"),
                dimensions=[(label, quality["dim_avg"][key]) for key, label in dims
                            if key in quality.get("dim_avg", {})],
                decision=decision["totals"], correlation=judge.get("correlation"),
                themes=content["themes"].most_common(4), sources=content["sources"].most_common(3),
                enabled=content["n_enabled_sources"], unused=len(content["never_used_sources"]),
                repeats=len(content["repeats"]))


def fmt(value):
    return str(value).replace(".", ",")


def bar(parts, total):
    cells = "".join(f'<td bgcolor="{color}" height="10" width="{100*n/total:.2f}%"></td>'
                    for n, color in parts if n)
    return f'<table role="presentation" width="100%" cellspacing="0"><tr>{cells}</tr></table>'


def reactions(counts):
    return " · ".join(f"{icon} {n}" for icon, n in zip("🔥👍😐", counts) if n)


def render(d):
    start, end = d["dates"]
    parts = ['<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
             '<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
             '<body style="margin:0;background:#070e1d"><div style="max-width:640px;margin:auto;'
             'background:#0f172a;color:#f1f5f9;font:16px/1.5 Arial,sans-serif;border-top:4px solid #22c55e">'
             '<div style="padding:24px 6%"><b style="font-size:26px">AYA</b> · Content Report<br>'
             f'{escape(start)} – {escape(end)} · {d["n"]} edições</div>']
    add = parts.append

    def section(label):
        add('<div style="padding:24px 6%;border-top:1px solid #334155">'
            f'<b style="font: bold 13px monospace;letter-spacing:1px;color:#64e6a1">{label}</b>')

    def title(text):
        add(f'<h2 style="font:normal 27px/1.2 Georgia,serif;margin:14px 0">{escape(text)}</h2>')

    def note(text):
        add(f'<p style="color:#cbd5e1;font-size:14px">{escape(text)}</p>')

    section("01 · UTILIDADE PARA PRODUTO")
    title("Quantas notícias podem mudar uma decisão?")
    counts = [d["decision"].get(k, 0) for k in "PTC"]
    total = sum(counts)
    if total:
        colors = ["#22c55e", "#a5b4fc", "#64748b"]
        add(f'<b style="font-size:52px;color:#64e6a1">{round(100*counts[0]/total)}%</b>'
            f' &nbsp; {counts[0]} de {total} itens')
        add(bar(zip(counts, colors), total))
        for label, n, color in zip(("Pode mudar uma decisão", "Técnico", "Contexto sem decisão"), counts, colors):
            add(f'<p><span style="color:{color}">●</span> {label} · <b>{n} ({round(100*n/total)}%)</b></p>')
        note("Classificação automática. Radar e Lançamentos ficam fora da conta. Percentuais arredondados.")
    else:
        note("Sem itens classificados nesta janela.")
    add("</div>")
    section("02 · QUALIDADE EDITORIAL")
    scores = d["scores"]
    if scores:
        title(f'Média de {fmt(d["avg"])} em 5')
        trend = d["trend"]
        if trend:
            note(f'Primeira metade {fmt(trend["first"])} → segunda metade {fmt(trend["second"])}')
        add('<table width="100%" role="presentation"><tr height="105">')
        for ed, score in scores:
            color = "#f3b67a" if score < 3 else "#94a3b8" if score == 3 else "#22c55e"
            add(f'<td valign="bottom" title="#{escape(str(ed))} · {score}/5">'
                f'<div style="background:{color};height:{int(score*20)}px"></div></td>')
        add("</tr></table>")
        dist = Counter(x[1] for x in scores)
        note(f'#{scores[0][0]} a #{scores[-1][0]} · ' +
             " · ".join(f"{dist[k]} com nota {k}" for k in sorted(dist)))
        for label, value in sorted(d["dimensions"], key=lambda item: -item[1]):
            add(f'<p>{escape(label)} · <b>{fmt(value)}</b></p>')
            add(bar([(value, "#94a3b8" if value >= 3 else "#f3b67a"), (5-value, "#334155")], 5))
        note("Avaliação automática. Confira a versão da régua antes de comparar períodos.")
    else:
        note("Sem avaliações disponíveis.")
    add("</div>")
    section("03 · FEEDBACK")
    votes = d["votes"]
    if votes:
        sums = [sum(col) for col in zip(*(v[3] for v in votes))]
        title(f"{sum(sums[:2])} de {sum(sums)} votos positivos")
        add(f'<p>{reactions(sums)}</p>')
        note(f'{len(votes)} de {d["n"]} edições com votos.')
        if d["correlation"] is not None:
            note(f'Correlação entre nota automática e voto médio de {fmt(d["correlation"])}.')
        title("Quais edições receberam mais votos?")
        for n, ed, date, counts, headline in votes:
            if n != votes[0][0]:
                break
            add('<div style="background:#1b2940;padding:16px;margin:8px 0;border-radius:10px">'
                f'<b style="color:#64e6a1">#{escape(str(ed))}</b> · {escape(date)} · '
                f'{n} {"voto" if n == 1 else "votos"} · {reactions(counts)}<br>{escape(headline)}</div>')
        note(f'{d["n"]-len(votes)} edições sem votos registrados. O voto vale para a edição inteira.')
    else:
        note("Sem votos registrados ou dados de feedback indisponíveis.")
    o = d["origins"]
    if any(o.values()):
        note(f'Por origem: {o["reader"]} de leitores, {o["editor"]} da editora (fora desta conta) e '
             f'{o["unidentified"]} sem identificação.')
    add("</div>")
    # Totais de clique só existem aqui: o repo é público e guarda apenas a ordem.
    if d.get("clicks") is not None:
        section("CLIQUES POR NOTÍCIA")
        clicks = [c for c in d["clicks"] if start <= c["date"] <= end]
        if clicks:
            title("Quais notícias receberam mais cliques?")
            for c in clicks[:5]:
                n = c["clicks"]
                add('<div style="background:#1b2940;padding:16px;margin:8px 0;border-radius:10px">'
                    f'<b style="color:#64e6a1">#{escape(str(c["edition"]))}</b> · {escape(c["date"])} · '
                    f'{n} {"clique" if n == 1 else "cliques"}<br>{escape(c["title"])}</div>')
            note(f'{sum(c["clicks"] for c in clicks)} cliques em {len(clicks)} notícias, já sem robôs '
                 'e repetições conhecidos. Pode incluir cliques internos.')
        else:
            note("Sem cliques registrados nesta janela.")
        add("</div>")
    section("04 · PAUTAS E FONTES")
    title("Temas mais frequentes")
    for theme, n in d["themes"]:
        add(f'<p>{escape(theme)} · <b>{n} de {d["n"]}</b></p>')
    if d["enabled"]:
        note(f'{d["enabled"]-d["unused"]} de {d["enabled"]} fontes habilitadas selecionadas.')
    note(" · ".join(f"{src} ({n})" for src, n in d["sources"]))
    note(f'{d["repeats"]} pares com entidades em comum. Isso por si só não comprova repetição de pauta.')
    add("</div>")
    section("05 · REVISÃO DA SEMANA")
    title("Qual decisão o leitor poderia tomar depois de ler?")
    for item in re.findall(r"^\*\*(P[012] .+?)\*\*$", d["md"], re.M)[:3]:
        add(f'<p style="background:#1b2940;padding:15px">{escape(item)}</p>')
    note("Hipóteses para revisão humana. Confira as evidências antes de alterar a curadoria.")
    add('<a style="color:#64e6a1" href="https://github.com/isisbramos/daily-scout/blob/main/reports/'
        + escape(d["filename"]) + '">Abrir relatório completo ↗</a></div></div></body></html>')
    return f"AYA · Content Report · {end}", d["md"], "".join(parts)


def load_clicks(path):
    """Totais do click_join.py. Sem arquivo legível, o painel sai sem a seção."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


if __name__ == "__main__":
    panel = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if len(sys.argv) > 2:
        panel["clicks"] = load_clicks(sys.argv[2])
    if not send_email(*render(panel)):
        sys.exit("Entrega do Content Report não confirmada")

"""Comentário do replay de prompt no PR (scripts/replay_comment.py)."""

from scripts.prompt_lint import METRICS
from scripts.replay_comment import MARKER, build_comment


def _result(**overrides):
    mean = {key: 0 for key, _ in METRICS}
    mean.update(overrides)
    return {"fixtures": {"a": {"runs": [mean], "failures": 0}}, "mean": mean}


def test_sem_regressao():
    out = build_comment(_result(meta_linguagem=1), _result(meta_linguagem=0), "https://x/run")
    assert out.startswith(MARKER)
    assert "✅ Sem regressão" in out and "melhorou em" in out and "⚠" not in out
    assert "https://x/run" in out


def test_regressao_marca_e_nomeia():
    out = build_comment(_result(), _result(score_no_texto=1.5))
    assert "⚠ Piorou em: score/nº de fontes no texto" in out
    assert "| score/nº de fontes no texto | 0 | 1.5 | +1.5 ⚠ |" in out


def test_falhas():
    assert "❌" in build_comment(_result(), None)
    assert "Sem base" in build_comment(None, _result())

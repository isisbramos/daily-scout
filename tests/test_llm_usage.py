import json
from types import SimpleNamespace

import pytest

import llm_usage


@pytest.fixture(autouse=True)
def _reset():
    llm_usage.reset()
    yield
    llm_usage.reset()


def _resp(prompt=100, completion=20, hit=60, miss=40):
    usage = SimpleNamespace(prompt_tokens=prompt, completion_tokens=completion,
                            total_tokens=prompt + completion,
                            prompt_cache_hit_tokens=hit, prompt_cache_miss_tokens=miss)
    return SimpleNamespace(usage=usage)


def test_track_returns_response_and_records_usage():
    r = _resp()
    assert llm_usage.track("curation", lambda: r, attempt=1) is r
    [call] = llm_usage.calls()
    assert call["stage"] == "curation" and call["ok"] is True and call["attempt"] == 1
    assert call["prompt_tokens"] == 100 and call["prompt_cache_hit_tokens"] == 60
    assert call["latency_ms"] >= 0


def test_track_records_failed_attempt_and_reraises():
    def boom():
        raise RuntimeError("rate limit")
    with pytest.raises(RuntimeError):
        llm_usage.track("curation", boom, attempt=2)
    [call] = llm_usage.calls()
    assert call["ok"] is False and "prompt_tokens" not in call


def test_response_without_usage_is_tolerated():
    llm_usage.track("coherence", lambda: SimpleNamespace())
    assert llm_usage.calls()[0]["stage"] == "coherence"


def test_summary_aggregates_by_stage():
    llm_usage.track("curation", lambda: _resp(prompt=100, completion=10))
    llm_usage.track("curation", lambda: _resp(prompt=200, completion=30))
    llm_usage.track("final_review", lambda: _resp(prompt=50, completion=5))
    s = llm_usage.summary()
    assert s["totals"]["calls"] == 3
    assert s["totals"]["prompt_tokens"] == 350
    assert s["by_stage"]["curation"]["calls"] == 2
    assert s["by_stage"]["curation"]["completion_tokens"] == 40


def test_save_writes_debug_and_appends_jsonl(tmp_path):
    llm_usage.track("curation", lambda: _resp())
    jsonl = tmp_path / "memory" / "llm_usage.jsonl"
    llm_usage.save("261", "modelo-x", debug_dir=str(tmp_path / "debug"), jsonl_path=str(jsonl),
                   pipeline_seconds=42.0)
    llm_usage.save("262", "modelo-x", jsonl_path=str(jsonl))
    detail = json.loads((tmp_path / "debug" / "edition_261_usage.json").read_text())
    assert detail["calls"][0]["stage"] == "curation"
    lines = [json.loads(l) for l in jsonl.read_text().splitlines()]
    assert [l["edition"] for l in lines] == ["261", "262"]
    assert "calls" not in lines[0] and lines[0]["pipeline_seconds"] == 42.0


def test_save_never_raises(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    # diretório impossível (um arquivo no caminho): falha aberta
    assert llm_usage.save("1", "m", jsonl_path=str(blocker / "sub" / "u.jsonl")) is None

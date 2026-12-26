import json
from unittest.mock import patch, Mock
import sys

import feedparser
import pytest
import requests

import pipeline
import corroboration
from pre_filter import _dedup_by_url
from scripts.t2_reddit import diagnose
from sources.base import SourceItem
from sources.reddit import RedditSource
from t2_trace import Trace, reference, selection


def feed(entries=None, broken=False, version="atom10"):
    return feedparser.FeedParserDict(entries=entries or [], version=version, bozo=broken)


ENTRY = {"title": "Teste privado", "link": "https://site.example/teste?s=privado"}
DECISION = {"title": ENTRY["title"], "url": ENTRY["link"]}


@pytest.mark.parametrize("reply,expected", [
    (feed(), "empty"), (feed(version=""), "unknown_format"), (feed(broken=True), "parse_error"),
    (feed([ENTRY], True), "partial_parse"), (feed([ENTRY]), "ok"),
    (requests.Timeout("privado"), "timeout"), (requests.ConnectionError("privado"), "connection_error"),
    (requests.HTTPError("privado", response=Mock(status_code=429)), "http_429"),
    (requests.HTTPError("privado", response=Mock(status_code=403)), "http_403"),
    (ValueError("privado"), "processing_error"),
])
def test_diagnostics_do_not_change_fetch(reply, expected):
    source = RedditSource({"subreddits": ["demo", "next"]})
    with patch("sources.reddit.fetch_feed", side_effect=[reply, feed([ENTRY])] * 2) as call, \
         patch("sources.reddit.time.sleep"):
        baseline = source.fetch()
        source.diagnostics = []
        assert source.fetch() == baseline
    assert call.call_count == 4
    assert [r["status"] for r in source.diagnostics] == [expected, "ok"]
    assert sum(r["items"] for r in source.diagnostics) == len(baseline)
    assert "privado" not in json.dumps(source.diagnostics)


@pytest.mark.parametrize("dry,flag", [("true", "false"), ("false", "true"), ("false", "false")])
def test_diagnostic_disabled(monkeypatch, dry, flag):
    monkeypatch.setenv("DRY_RUN", dry)
    monkeypatch.setenv(corroboration.FLAG, flag)
    with patch("sources.reddit.fetch_feed") as call, pytest.raises(SystemExit):
        diagnose()
    call.assert_not_called()


def test_diagnose_reads_only_configured_communities(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "true")
    monkeypatch.setenv(corroboration.FLAG, "true")
    with patch("sources.reddit.fetch_feed", return_value=feed()) as call, \
         patch("sources.reddit.time.sleep"):
        results = diagnose()
    assert len(results) == call.call_count > 0
    assert all(r["status"] == "empty" for r in results)


def test_summary_provenance_and_final_sections(tmp_path):
    first = SourceItem("T", ENTRY["link"], "feed", "Feed")
    donor = SourceItem("T", ENTRY["link"] + "/", "blog", "Blog", extra={"summary": "privado"})
    item, = _dedup_by_url([first, donor], track_origins=True)
    trace = Trace("local")
    trace.inputs([item], [{"summary": "privado", "excerpt": "texto"}])
    trace.stage("model", {"main_find": DECISION})
    trace.stage("final", {"main_find": {"url": "unknown"}, "quick_finds": [DECISION]})
    trace.save(tmp_path)
    raw = next(tmp_path.glob("t2_trace_*.json")).read_text()
    assert all(x not in raw for x in ("privado", "site.example", "texto"))
    data = json.loads(raw)
    row, = data["items"]
    assert (row["summary_chars"], row["excerpt_chars"]) == (7, 5)
    assert row["inherited"] and row["summary_from"] == "blog"
    assert row["summary_ref"] == reference(donor.url)
    assert data["stages"]["model"]["slots"][row["ref"]] == ["main_find:0"]
    assert data["stages"]["final"]["slots"][row["ref"]] == ["quick_finds:0"]
    assert data["stages"]["final"]["unmatched"] == ["main_find:0"]
    assert selection([row, row], {"radar": [DECISION]})["unmatched"] == ["radar:0"]


def test_trace_uses_actual_prompt_and_offline_model(monkeypatch):
    monkeypatch.setenv(corroboration.FLAG, "true")
    item = SourceItem("Item", ENTRY["link"], "techcrunch", "TechCrunch",
                      extra={"summary": "Resumo", "article_excerpt": "Texto"})
    answer = {"main_find": dict(DECISION), "quick_finds": []}
    sdk = Mock()
    create = sdk.OpenAI.return_value.chat.completions.create
    create.return_value.choices = [Mock(finish_reason="stop", message=Mock(content=json.dumps(answer)))]
    trace = Trace("demo")
    with (patch.dict(sys.modules, {"openai": sdk}), patch.object(pipeline, "DRY_RUN", True),
          patch.object(pipeline, "DEEPSEEK_API_KEY", "offline"),
          patch.object(pipeline, "load_recent_editions", return_value=[]),
          patch.object(pipeline, "load_recent_headlines", return_value=[]),
          patch.object(pipeline.llm_usage, "track", lambda stage, fn, **kw: fn()),
          patch("socket.socket.connect", side_effect=AssertionError("rede"))):
        pipeline.curate_and_write([item], max_retries=1)
        original = create.call_args
        pipeline.curate_and_write([item], max_retries=1, trace=trace)
    assert original == create.call_args and create.call_count == 2
    assert trace.data["items"][0]["excerpt_chars"] == 5
    assert trace.data["stages"]["model"]["slots"][reference(item.url)] == ["main_find:0"]


@pytest.mark.parametrize("dry,flag,debug", [(True, True, True), (True, True, False),
                                            (True, False, True), (False, True, True)])
def test_pipeline_gate_and_failure(monkeypatch, dry, flag, debug):
    monkeypatch.setenv(corroboration.FLAG, str(flag))
    with (patch.object(pipeline, "DRY_RUN", dry), patch.object(pipeline, "DEBUG_SAVE", debug),
          patch.object(pipeline, "_validate_env"), patch.object(pipeline, "load_config", return_value={}),
          patch.object(pipeline, "fetch_all_sources", return_value=[]) as fetch,
          patch.object(pipeline, "send_fallback") as fallback, patch.object(Trace, "save") as save,
          pytest.raises(SystemExit)):
        pipeline.run_pipeline()
    assert save.call_count == int(dry and flag and debug)
    assert ("trace" in fetch.call_args.kwargs) == bool(save.call_count)
    if dry and flag:
        fallback.assert_not_called()


def test_abstention_keeps_diagnostic_without_delivery(monkeypatch, tmp_path):
    monkeypatch.setenv(corroboration.FLAG, "true")
    source = RedditSource({"subreddits": ["demo"]})
    with (patch.object(pipeline, "_validate_env"), patch.object(pipeline, "DRY_RUN", True),
          patch.object(pipeline, "DEBUG_SAVE", True), patch.object(pipeline, "__file__", str(tmp_path/"pipeline.py")),
          patch.object(pipeline.SourceRegistry, "create_sources", return_value=[source]),
          patch("sources.reddit.fetch_feed", return_value=feed([ENTRY])), patch("sources.reddit.time.sleep"),
          patch.object(pipeline, "filter_items", side_effect=lambda items, config: items),
          patch.object(pipeline, "curate_and_write", side_effect=corroboration.NoEligibleHighlight("privado")),
          patch.object(pipeline, "send_fallback") as fallback,
          patch.object(pipeline, "send_via_buttondown") as send, pytest.raises(SystemExit)):
        pipeline.run_pipeline()
    raw = next((tmp_path / "debug").glob("t2_trace_*.json")).read_text()
    assert "privado" not in raw
    assert json.loads(raw)["abstained"] is True
    assert json.loads(raw)["reddit"] == [{"community": "demo", "items": 1, "status": "ok"}]
    fallback.assert_not_called()
    send.assert_not_called()

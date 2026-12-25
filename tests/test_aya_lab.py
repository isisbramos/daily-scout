import json
import os
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests
import yaml

import aya_lab as lab
import lab_receipts
import pipeline

RECIPIENT = "private@example.org"
IMPACT = "O ganho depende de quem pode autorizar a alteração no arquivo."


@pytest.fixture()
def sample(tmp_path, monkeypatch):
    monkeypatch.setenv("SMTP_USER", "sender@example.org")
    monkeypatch.setenv("SMTP_PASSWORD", "dummy")
    monkeypatch.setenv("AYA_LAB_TO", RECIPIENT)
    monkeypatch.setattr(pipeline, "TRACK_BASE_URL", "https://tracking.test/r")
    monkeypatch.setattr(pipeline, "EDITION_NUMBER", "270")
    monkeypatch.setattr(pipeline, "load_pending_notice", lambda: "")
    monkeypatch.delenv("UPDATE_NOTICE", raising=False)
    main = dict(title="Figma & Slack", body="Fato original. → No seu trabalho: Leitura antiga.",
                source="Release", url="https://example.org/a?a=1&b=2",
                display_url="example.org/a", bullets=["Detalhe preservado."])
    content = dict(main_find=main, correspondent_intro="Abertura original",
                   quick_finds=[dict(title="Outra pauta", url="https://example.org/q",
                                     display_url="example.org/q", signal="Fato B. → No seu trabalho: Manter B.")],
                   launches=[dict(title="Novidade", url="https://example.org/l", display_url="example.org/l")],
                   radar=[dict(title="Sinal", url="https://example.org/r", display_url="example.org/r")])
    page = pipeline.render_email(content, 15, 4, ["release"], "1s")
    (tmp_path / "edition_270.html").write_text(page)
    for key, obj in [("usage", {"edition": "270"}), ("curation", content),
                     ("items", [{"url": main["url"], "summary": "Descrição da fonte."}])]:
        (tmp_path / f"edition_270_{key}.json").write_text(json.dumps(obj))
    return tmp_path, [{"edition": "270", "main_find": main}], content, page


def test_full_copy_only_changes_main_and_removes_tracking(sample):
    folder, memory, content, page = sample
    *_, payload = lab.inputs(folder, "270", memory)
    assert "Descrição da fonte" in payload and "Leitura antiga" not in payload
    assert "tracking.test" in page and "rating=fire" in page
    copy = lab.render(page, content, IMPACT)
    for kept in ["Abertura original", "Fato original", "Detalhe preservado", "Outra pauta",
                 "Manter B.", "Novidade", "Sinal", "AYA LAB", 'href="https://example.org/a?a=1&amp;b=2"']:
        assert kept in copy
    assert copy.count(IMPACT) == 1
    for removed in ("Leitura antiga", "tracking.test", "rating=", "feedback.html"):
        assert removed not in copy


@pytest.mark.parametrize("address", [None, "", "x@a.org,y@b.org", "a@b.org\nBcc:x@y.org", "a@b.org;"])
def test_refuse_invalid_recipient_before_generation(sample, address):
    folder, memory, *_ = sample
    with patch.object(lab, "generate") as generate, pytest.raises(ValueError):
        lab.deliver(folder, "270", memory, Mock(), address)
    generate.assert_not_called()


def test_delivery_evidence_and_template_required(sample):
    folder, memory, content, page = sample
    with pytest.raises(ValueError):
        lab.inputs(folder, "270", [])
    with pytest.raises(ValueError):
        lab.render(page.replace(lab.LABEL, "Outra estrutura"), content, IMPACT)
    with pytest.raises(ValueError):
        lab.render(page, content, "<script>Teste de markup</script>")
    (folder / "edition_270_usage.json").unlink()
    with pytest.raises(FileNotFoundError):
        lab.inputs(folder, "270", memory)


def test_exactly_one_smtp_envelope(sample):
    folder, memory, *_ = sample
    claim = Mock(side_effect=[True, False])
    with patch.object(lab, "generate", return_value=IMPACT), patch("smtplib.SMTP_SSL") as smtp:
        for _ in range(2):
            lab.deliver(folder, "270", memory, claim, RECIPIENT)
    send = smtp.return_value.__enter__.return_value.send_message
    send.assert_called_once()
    assert send.call_args.kwargs["to_addrs"] == [RECIPIENT]
    msg = send.call_args.args[0]
    assert msg["To"] == RECIPIENT and not msg["Cc"] and not msg["Bcc"]
    assert msg["Subject"].startswith("[AYA LAB] AYA #270")
    assert IMPACT in msg.get_body(("html",)).get_content()


def test_reservation_failure_stops_smtp(sample):
    folder, memory, *_ = sample
    with patch.object(lab, "generate", return_value=IMPACT), patch.object(lab, "mail") as mail:
        with pytest.raises(requests.HTTPError):
            lab.deliver(folder, "270", memory, Mock(side_effect=requests.HTTPError), RECIPIENT)
        mail.assert_not_called()


@pytest.mark.parametrize("status,expected", [(201, True), (422, False), (409, False)])
def test_atomic_claim_on_separate_branch(status, expected):
    with patch.dict(os.environ, {"GH_TOKEN": "dummy", "GITHUB_REPOSITORY": "example/project"}), \
         patch.object(requests, "get"), patch.object(requests, "put", return_value=Mock(status_code=status)) as put:
        assert lab_receipts.reserve_once("270") is expected
        data = put.call_args.kwargs["json"]
        assert data["branch"] == "aya-lab-receipts" and "sha" not in data


def test_workflow_bound_to_real_official_run():
    workflow = Path(".github/workflows/aya-lab.yml").read_text()
    source = Path(".github/workflows/daily-scout.yml").read_text()
    assert "BUTTONDOWN" not in workflow and "TRACK_BASE_URL" not in workflow
    assert "Persist editorial memory" in workflow and "Persist editorial memory" in source
    assert "github.event.workflow_run.id" in workflow
    assert yaml.safe_load(workflow)["jobs"]["lab"]["if"].find("head_repository.full_name") >= 0


def test_missing_secrets_and_duplicate_callouts(sample, monkeypatch):
    folder, memory, content, page = sample
    monkeypatch.delenv("SMTP_PASSWORD")
    with patch.object(lab, "generate") as generate, pytest.raises(ValueError):
        lab.deliver(folder, "270", memory, Mock(), RECIPIENT)
    generate.assert_not_called()
    with pytest.raises(ValueError):
        lab.render(page.replace(lab.LABEL, lab.LABEL + '</span><span x>abc</span>' + lab.LABEL),
                   content, IMPACT)


def test_model_budget_and_invalid_output(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "dummy")
    with patch("openai.OpenAI") as factory:
        complete = factory.return_value.__enter__.return_value.chat.completions.create
        reply = Mock(finish_reason="stop")
        reply.message.content = json.dumps({"impacto": IMPACT})
        complete.return_value.choices = [reply]
        assert lab.generate("dados") == IMPACT
        assert factory.call_args.kwargs["max_retries"] == 0
        assert complete.call_args.kwargs["max_tokens"] == 400
        reply.finish_reason = "length"
        with pytest.raises(ValueError):
            lab.generate("dados")
        reply.finish_reason = "stop"
        reply.message.content = '{"impacto":"texto","subject":"mensagem indevida"}'
        with pytest.raises(ValueError):
            lab.generate("dados")

def test_wrong_private_address_never_connects(sample):
    with patch("smtplib.SMTP_SSL") as smtp, pytest.raises(ValueError):
        lab.mail("270", "Assunto", "Corpo", "other@example.org")
    smtp.assert_not_called()


def test_lab_uses_private_digest_destination_without_extra_secret():
    workflow = yaml.safe_load(Path(".github/workflows/aya-lab.yml").read_text())
    step = workflow["jobs"]["lab"]["steps"][-1]
    assert step["env"]["AYA_LAB_TO"] == "${{ secrets.DIGEST_EMAIL_TO || secrets.SMTP_USER }}"
    assert "BUTTONDOWN_API_KEY" not in step["env"]

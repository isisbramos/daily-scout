"""Layout do e-mail (08/12): callout "No seu trabalho", bullets sem seta dupla, linha do link limpa."""

from pipeline import highlight_no_seu_produto, is_work_line, link_domain, render_email, strip_leading_arrow


def _content():
    return {
        "correspondent_intro": "Recorte do dia.",
        "main_find": {
            "title": "Alibaba lança HappyWan",
            "body": "Corpo do achado.",
            "bullets": [
                "Segundo o SCMP Tech, gera 45 segundos.",
                "→ Ponto com seta do LLM.",
                "→ No seu trabalho: teste antes de trocar o gerador.",
            ],
            "url": "https://scmp.com/tech/x", "display_url": "scmp.com/tech/x", "source": "SCMP Tech",
            "source_title": "Alibaba's HappyWan model stretches AI video clips to 45 seconds",
        },
        "quick_finds": [
            {"title": "Cohere lança Transcribe 2", "signal": "Modelo aberto. → No seu trabalho: dá para rodar local.",
             "url": "https://simonwillison.net/2026/x", "display_url": "simonwillison.net/2026/x",
             "source": "Simon Willison"},
        ],
        "radar": [],
    }


def test_callout_aceita_no_seu_trabalho_e_no_seu_produto():
    for label in ("trabalho", "produto"):
        out = highlight_no_seu_produto(f"Texto. → No seu {label}: faça X.")
        assert "O que muda pra você?</span>" in out and "faça X." in out and "→" not in out


def test_sem_linha_de_trabalho_texto_intacto():
    assert highlight_no_seu_produto("Só texto.") == "Só texto."


def test_helpers():
    assert is_work_line("→ No seu trabalho: x") and not is_work_line("Segundo o SCMP")
    assert strip_leading_arrow("→ algo") == "algo" and strip_leading_arrow("-> algo") == "algo"
    assert link_domain("www.simonwillison.net/2026/x") == "simonwillison.net"
    assert link_domain("https://arxiv.org/abs/1") == "arxiv.org"


def test_email_sem_seta_dupla_sem_rotulos_antigos():
    html = " ".join(render_email(_content(), 300, 40, ["scmp_tech"], "1s").split())
    assert "-&gt; →" not in html and "&gt;</span> →" not in html
    assert "signal:</span>" not in html and "src: " not in html and ":: " not in html
    # bullet com a linha de trabalho vira callout, uma vez só
    assert html.count("O que muda pra você?</span>") == 2  # main find + quick find
    assert "Ponto com seta do LLM." in html and "→ Ponto" not in html
    assert "SCMP Tech &middot; scmp.com" in html
    assert "Simon Willison &middot; simonwillison.net" in html
    assert "break-all" not in html


def test_linha_de_trabalho_no_body_e_no_bullet_aparece_uma_vez():
    """Ed. 262: o LLM pôs a mesma linha no body e num bullet; o callout saiu duplicado."""
    content = _content()
    line = "→ No seu trabalho: teste antes de trocar o gerador."
    content["main_find"]["body"] = "Corpo do achado. " + line
    content["quick_finds"] = []
    html = " ".join(render_email(content, 300, 40, ["scmp_tech"], "1s").split())
    assert html.count("O que muda pra você?</span>") == 1
    assert html.count("teste antes de trocar o gerador.") == 1
    # os bullets normais continuam
    assert "Segundo o SCMP Tech, gera 45 segundos." in html


def test_destaque_promovido_nao_repete_o_texto():
    """Ed. 262: destaque trocado por quick find saía com o mesmo texto no body e nos bullets."""
    from memory_store import promote_quick_find_to_main

    qf = {
        "title": "Nano Banana 3 chega à Busca do Google",
        "source": "HackerNews",
        "signal": ("O anúncio descreve edição de imagem dentro da Busca. Nano Banana é a linha "
                   "de imagem do Google. → No seu trabalho: teste antes de abrir um pedido."),
        "url": "https://blog.google/x", "display_url": "blog.google/x",
    }
    main = promote_quick_find_to_main(qf)
    assert "→" not in main["body"]
    assert main["bullets"] == ["→ No seu trabalho: teste antes de abrir um pedido."]

    content = _content()
    content["main_find"] = main
    content["quick_finds"] = []
    html = " ".join(render_email(content, 300, 40, ["hackernews"], "1s").split())
    assert html.count("edição de imagem dentro da Busca") == 1
    assert html.count("linha de imagem do Google") == 1
    assert html.count("teste antes de abrir um pedido.") == 1
    assert html.count("O que muda pra você?</span>") == 1

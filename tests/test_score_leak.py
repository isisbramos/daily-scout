"""[2026-12-09] Score e contagem de fontes não vão para o texto do leitor (ed. 262)."""

from pipeline import SCORE_LEAK_PATTERNS, validate_tone


def test_pega_os_casos_da_262_e_dos_exemplos_antigos():
    for text in (
        "o anúncio apareceu em três fontes ao mesmo tempo",
        "no HackerNews, onde somou 1.085 pontos",
        "Segundo post com alta tração no HackerNews",
        "notícia também em destaque no HackerNews e Reddit",
        "notícia reportada tanto no TechCrunch quanto no Verge",
        "o post teve 312 comentários",
    ):
        assert SCORE_LEAK_PATTERNS.search(text), text


def test_nao_pega_numero_comum():
    for text in (
        "o modelo gera vídeos de 45 segundos",
        "a empresa tem 3 fontes de receita",
        "o plano custa 20 dólares e dá 1.500 créditos",
        "aprovada em dois turnos na Câmara",
    ):
        assert not SCORE_LEAK_PATTERNS.search(text), text


def test_validate_tone_marca_score():
    content = {
        "main_find": {"title": "Nano Banana 3 chega à Busca", "body": "Somou 1.085 pontos no HackerNews.",
                      "bullets": []},
        "quick_finds": [{"title": "X", "signal": "Apareceu em duas fontes."}],
        "correspondent_intro": "",
    }
    tags = [w for w in validate_tone(content) if w.startswith("[SCORE]")]
    assert len(tags) == 2

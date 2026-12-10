"""Transmissão reescrita depois de troca do achado: mesmas checagens do texto do leitor."""

from pipeline import intro_problems

CONTENT = {"main_find": {"title": "Microsoft adiciona resumos de reunião com IA ao Teams empresarial"}}


def test_intro_limpa_passa():
    assert intro_problems("Hoje a edição trata de ferramentas que você já paga e de quem decide o que elas fazem.", CONTENT) == []


def test_pega_hype():
    assert "[HYPE]" in intro_problems("Uma semana revolucionária para quem usa IA.", CONTENT)


def test_pega_meta():
    assert "[META]" in intro_problems("O post não detalha o preço, mas vale olhar.", CONTENT)


def test_pega_score():
    assert "[SCORE]" in intro_problems("O tema apareceu em três fontes ao mesmo tempo.", CONTENT)


def test_pega_recontagem_do_titulo():
    assert "[REPEAT]" in intro_problems("A Microsoft adiciona resumos de reunião com IA ao Teams empresarial hoje.", CONTENT)

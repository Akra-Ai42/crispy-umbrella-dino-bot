from backend.core.parsing import parse_structured


def test_parse_complet():
    r, v, s = parse_structured("VERDICT: VRAI\nRÉPONSE: Oui mon ami !\nREBONDS: a | b | c")
    assert r == "Oui mon ami !"
    assert v == "VRAI"
    assert s == ["a", "b", "c"]


def test_parse_texte_simple():
    r, v, s = parse_structured("juste du texte")
    assert r == "juste du texte" and v is None and s == []


def test_parse_a_verifier():
    _, v, _ = parse_structured("VERDICT: À VÉRIFIER\nRÉPONSE: hmm")
    assert v == "À VÉRIFIER"

from backend.core.persona import level_for_age, system_prompt


def test_niveaux():
    assert level_for_age(8) == "enfant"
    assert level_for_age(14) == "ado"
    assert level_for_age(30) == "adulte"


def test_prompt_structure_contient_format():
    p = system_prompt("Lina", "enfant", 8, "fr", True, True)
    assert "Lina" in p and "VERDICT" in p and "REBONDS" in p


def test_prompt_plain_sans_format():
    p = system_prompt("Lina", "enfant", 8, "fr", True, structured=False)
    assert "VERDICT" not in p


def test_prompt_arabe():
    assert "arabe" in system_prompt("Lina", "enfant", 8, "ar").lower()

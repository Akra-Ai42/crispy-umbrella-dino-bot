from backend.core.persona import level_for_age, system_prompt


def test_niveaux():
    assert level_for_age(8) == "enfant"
    assert level_for_age(14) == "ado"
    assert level_for_age(30) == "adulte"


def test_prompt_enfant_contient_prenom():
    p = system_prompt("Lina", "enfant", 8)
    assert "Lina" in p
    assert "enfant" in p.lower()

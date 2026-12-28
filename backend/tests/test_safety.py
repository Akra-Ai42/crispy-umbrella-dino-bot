from backend.core.safety import is_safe, SAFE_REDIRECT


def test_message_sain():
    assert is_safe("Raconte-moi une blague de dinosaure")


def test_bloque_sujet_proscrit():
    assert not is_safe("parle-moi de la violence")
    assert not is_safe("VIOLENCE en majuscules")


def test_vide_est_sain():
    assert is_safe("")
    assert is_safe(None)


def test_redirect_non_vide():
    assert "adulte" in SAFE_REDIRECT.lower()

from backend.core.lang import detect_language


def test_francais():
    assert detect_language("bonjour Dino") == "fr"


def test_arabe():
    assert detect_language("مرحبا") == "ar"

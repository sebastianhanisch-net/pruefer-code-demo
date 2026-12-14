"""Randfälle der Kernroutinen (DEMO-PLAYBOOK §12): kleinste n, Grenzen inklusive, Gleichstände, ungültige Eingaben der Textfelder."""

import pytest

import prc_codec as K
import prc_evaluation as ev
import prc_zaehlen as Z
from prc_baum import alle_baeume, form_und_automorphismen, norm


def test_genau_zwei_und_drei_knoten():
    """n = 2: ein Baum, leerer Code; n = 3: drei Bäume, Code der Länge 1 (der Zweig `n < 3` darf bei genau n = 3 nicht greifen)."""
    assert alle_baeume(2) == {norm([(1, 2)])} and Z.cayley(2) == 1
    assert {K.decode(c, 3) for c in ((1,), (2,), (3,))} == alle_baeume(3)
    assert K.codiere(norm([(1, 2), (2, 3)]), 3) == (2,)


def test_ein_knoten_und_leerer_code():
    assert K.decode((), 1) == frozenset() and K.codiere(frozenset(), 1) == () and Z.cayley(1) == 1


def test_grenzen_des_codes_gelten_inklusive():
    """Einträge 1 und n sind erlaubt, 0 und n+1 nicht; Länge n−2 ist genau richtig, n−3 und n−1 nicht."""
    assert K.parse_code("1,6,1,6", 6) == (1, 6, 1, 6)
    for text in ("0,1,1,1", "7,1,1,1", "1,1,1", "1,1,1,1,1"):
        with pytest.raises(ValueError):
            K.parse_code(text, 6)
    assert K.parse_code(",".join(["1"] * 400), 402) == (1,) * 400
    with pytest.raises(ValueError):
        K.parse_code(",".join(["1"] * 401), 403)


def test_leere_und_seltsame_eingaben_des_codefelds():
    a = ev.analyse_code(6, "", 5)                                  # leer = Zufallscode
    assert a.ok and a.quelle == "Zufall" and len(a.code) == 4
    assert ev.analyse_code(6, "   ", 5) == a                       # nur Leerzeichen zählen als leer
    for text in ("3,3,4,4,", "3,,3 4;4", "  3 ,3,4,  4 "):          # überzählige Trenner und Leerzeichen sind erlaubt
        assert ev.analyse_code(6, text, 5).code == (3, 3, 4, 4), text
    for text in ("x", "3,3,4", "3.5,3,4,4", "-1,3,4,4"):            # keine ganze Zahl, falsche Länge, Bruch, negativ: deutsche Meldung statt Absturz
        r = ev.analyse_code(6, text, 5)
        assert not r.ok and r.fehler, text


def test_gradvektor_grenzen_und_unsinn():
    assert ev.analyse_grad("1,1", 1).anzahl == 1                   # n = 2: der einzige Baum (Summe 2n−2 = 2)
    assert ev.analyse_grad("1,1", 1).gueltig
    assert not ev.analyse_grad("2,0", 1).gueltig and not ev.analyse_grad("0,2", 1).gueltig      # Grad 0, Summe stimmt zufällig
    assert ev.analyse_grad("1", 1).fehler and ev.analyse_grad("", 1).fehler and ev.analyse_grad("1,x", 1).fehler
    zwoelf = "1," + ",".join(["2"] * 10) + ",1"
    g = ev.analyse_grad(zwoelf, 1)
    assert g.gueltig and g.anzahl == 3628800                           # Pfad mit festen Enden bei n = 12: 10!
    assert ev.analyse_grad(",".join(["1"] * 13), 1).fehler


def test_gleichstaende_im_gradvektor_zaehlen_beschriftet():
    """Zwei gleiche Grade ändern die Zahl nicht: (2,2,1,1) und (1,1,2,2) haben beide 2 Bäume, Pfade 3-1-2-... sind verschiedene beschriftete Bäume."""
    assert Z.anzahl_baeume_gradvektor([2, 2, 1, 1]) == Z.anzahl_baeume_gradvektor([1, 1, 2, 2]) == 2


def test_automorphismen_kleiner_faelle():
    assert form_und_automorphismen(frozenset({(1, 2)}), 2)[1] == 2
    assert form_und_automorphismen(norm([(1, 2), (2, 3)]), 3)[1] == 2
    assert form_und_automorphismen(norm([(1, 2), (1, 3), (1, 4), (1, 5)]), 5)[1] == 24

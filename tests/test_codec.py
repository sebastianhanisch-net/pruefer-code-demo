"""Kodieren und Dekodieren: Handwerte H1 und H8, alle vier Dekoder gleich, Hin und zurück, Zugriffszählung, Randfälle, eingebaute Fehler (H11)."""

import itertools
import random

import pytest

import prc_codec as K
from conftest import H1_CODE, H1_GRADE, H1_KANTEN, H1_N
from prc_baum import alle_baeume, grade, ist_baum, norm


def test_h1_kodieren_von_hand():
    assert K.codiere(H1_KANTEN, H1_N) == H1_CODE


def test_h1_dekodieren_mit_jedem_dekoder():
    assert K.decode_definition(H1_CODE, H1_N) == H1_KANTEN
    assert K.decode_naiv(H1_CODE, H1_N)[0] == H1_KANTEN
    assert K.decode_naiv_schnell(H1_CODE, H1_N)[0] == H1_KANTEN
    assert K.decode_zeiger(H1_CODE, H1_N)[0] == H1_KANTEN
    assert K.decode_heap(H1_CODE, H1_N)[0] == H1_KANTEN
    assert K.decode(H1_CODE, H1_N) == H1_KANTEN


def test_h1_grad_ist_eins_plus_haeufigkeit():
    assert K.gradvektor(H1_CODE, H1_N) == H1_GRADE == grade(H1_KANTEN, H1_N)


def test_h8_zugriffe_von_hand_gezaehlt():
    """Naiv: 6 (Anlegen) + 2*4 (Häufigkeiten) = 14, Suchläufe 1 + 2 + 3 + 5 = 11, je Schritt 3 Schreib-/Lesezugriffe = 12, Schlussabfrage 6: 43.
    Zeiger: 14 + 1 (erster Zeiger) + 2 je Schritt (8) + Zeigerbewegungen 1 + 1 + 2 = 27 = 6n - 9."""
    assert K.decode_naiv(H1_CODE, H1_N)[1] == 14 + 11 + 12 + 6 == 43
    assert K.decode_zeiger(H1_CODE, H1_N)[1] == 14 + 1 + 8 + 4 == 27 == 6 * H1_N - 9
    assert K.decode_naiv_schnell(H1_CODE, H1_N)[1] == 43


def test_heap_vergleiche_sind_deterministisch_und_wachsen_mit_n():
    """Die Heap-Einheit (Vergleiche) ist nicht von Hand gezählt (sie hängt an heapq); geprüft wird nur, dass sie wiederholbar ist und beim Pfad-Code mit n wächst."""
    v = K.decode_heap(H1_CODE, H1_N)[1]
    assert v == K.decode_heap(H1_CODE, H1_N)[1] > 0
    kleine = K.decode_heap(tuple(range(2, 20)), 20)[1]
    grosse = K.decode_heap(tuple(range(2, 200)), 200)[1]
    assert 0 < kleine < grosse


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_alle_codes_alle_dekoder_gleich_und_hin_und_zurueck(n):
    wahr = alle_baeume(n)
    gesehen = set()
    for c in itertools.product(range(1, n + 1), repeat=max(n - 2, 0)):
        t = K.decode_definition(c, n)
        assert t == K.decode_naiv(c, n)[0] == K.decode_naiv_schnell(c, n)[0] == K.decode_zeiger(c, n)[0] == K.decode_heap(c, n)[0]
        assert K.codiere(t, n) == c
        assert K.decode_naiv(c, n)[1] == K.decode_naiv_schnell(c, n)[1]
        gesehen.add(t)
    assert gesehen == wahr


def test_zeiger_braucht_6n_minus_9_zugriffe_fuer_jeden_code_bis_n_7():
    for n in range(2, 8):
        zugriffe = {K.decode_zeiger(c, n)[1] for c in itertools.product(range(1, n + 1), repeat=n - 2)}
        assert zugriffe == {6 * n - 9}, n


def test_stern_code_und_pfad_code_bei_grossem_n():
    for n in (20, 40, 80, 161):
        stern = tuple([n] * (n - 2))
        assert K.decode_zeiger(stern, n)[1] == 6 * n - 9
        assert 2 * K.decode_naiv(stern, n)[1] == n * n + 11 * n - 18        # n^2/2 + 5,5 n - 9
        t = K.decode_zeiger(stern, n)[0]
        assert t == norm((i, n) for i in range(1, n))
        pfad = tuple(range(2, n))
        tp = K.decode_zeiger(pfad, n)[0]
        assert tp == norm((i, i + 1) for i in range(1, n)) and K.codiere(tp, n) == pfad


def test_zufallscodes_grosse_n_alle_dekoder_gleich():
    rng = random.Random(3)
    for n in (7, 30, 66, 200, 500):
        c = tuple(rng.randint(1, n) for _ in range(n - 2))
        a, b, h = K.decode_zeiger(c, n), K.decode_naiv_schnell(c, n), K.decode_heap(c, n)
        assert a[0] == b[0] == h[0] == K.decode_definition(c, n) and ist_baum(a[0], n)
        assert K.codiere(a[0], n) == c and a[1] == 6 * n - 9


def test_randfaelle_n1_n2_n3():
    assert K.decode_zeiger((), 2)[0] == norm([(1, 2)]) and K.codiere(norm([(1, 2)]), 2) == ()
    assert K.decode_zeiger((), 1) == (frozenset(), 0) and K.decode_definition((), 1) == frozenset()
    assert {K.decode_zeiger((v,), 3)[0] for v in (1, 2, 3)} == alle_baeume(3)
    for c in ((1, 1, 1), (4, 4, 4)):                              # lauter gleiche Einträge: Stern
        t = K.decode_zeiger(c, 5)[0]
        assert max(grade(t, 5)) == 4


@pytest.mark.parametrize("schlecht,n", [((0, 1), 4), ((1, 5), 4), ((1,), 4), ((1, 1, 1), 4), ((1, 2), 2)])
def test_ungueltiger_code_wird_abgelehnt(schlecht, n):
    for f in (K.decode_zeiger, K.decode_naiv, K.decode_naiv_schnell, K.decode_heap, K.decode_definition):
        with pytest.raises(ValueError):
            f(schlecht, n)


def test_parse_code_meldungen():
    assert K.parse_code("3, 3 ,4;4", 6) == (3, 3, 4, 4)
    for text, wort in (("0,1,2,3", "Eintrag 0"), ("1,2,3", "genau 4"), ("a,1,2,3", "keine ganze Zahl"), ("1,2,3,4,5", "genau 4"), ("1,2,3,7", "Eintrag 7")):
        with pytest.raises(ValueError, match=wort):
            K.parse_code(text, 6)
    with pytest.raises(ValueError, match="Zu viele"):
        K.parse_code(",".join(["1"] * 401), 6)


def test_schritt_tabelle_h1():
    z = K.schritt_tabelle(H1_CODE, H1_N)
    assert [(r["schritt"], r["eintrag"], r["blatt"], r["kante"]) for r in z] == [
        (1, 3, 1, (1, 3)), (2, 3, 2, (2, 3)), (3, 4, 3, (3, 4)), (4, 4, 5, (4, 5)), (5, None, 4, (4, 6))]
    assert z[0]["rest"] == (3, 3, 4, 4) and z[3]["rest"] == (4,)


# ---------------------------------------------------------------------------------------------------------------------- eingebaute Fehler (H11)

def _pruefungen(decoder, n):
    """Die zwei Prüfungen der App: (a) Menge gleich Aufzählung, (b) Hin und zurück; gibt (menge_ok, hin_zurueck_fehler, kein_baum) zurück."""
    wahr = alle_baeume(n)
    codes = list(itertools.product(range(1, n + 1), repeat=n - 2))
    bilder = [decoder(c, n) for c in codes]
    kein_baum = sum(1 for t in bilder if t is None or not ist_baum(t, n))
    menge_ok = {t for t in bilder if t is not None} == wahr and len(set(bilder)) == len(wahr)
    hz = sum(1 for c, t in zip(codes, bilder) if t is not None and ist_baum(t, n) and K.codiere(t, n) != c)
    return menge_ok, hz, kein_baum


def _falsch_grad_ohne_plus_eins(code, n):
    deg = [0] * (n + 1)
    for v in code:
        deg[v] += 1
    kanten = []
    for v in code:
        kand = [i for i in range(1, n + 1) if deg[i] == 0 and i != v]
        if not kand:
            return None
        blatt = min(kand)
        kanten.append((blatt, v))
        deg[blatt] = -1
        deg[v] -= 1
    return frozenset(kanten)


def test_richtiger_dekoder_besteht_beide_pruefungen():
    for n in (4, 5):
        assert _pruefungen(lambda c, n: K.decode_zeiger(c, n)[0], n) == (True, 0, 0)


def test_fehler_a_grad_ohne_plus_eins_wird_vom_baumtest_gefunden():
    menge_ok, hz, kein_baum = _pruefungen(_falsch_grad_ohne_plus_eins, 4)
    assert not menge_ok and kein_baum == 16            # 16 von 16 Codes ergeben keinen Baum


def test_fehler_b_groesstes_blatt_menge_gleich_aber_hin_und_zurueck_scheitert():
    for n, abw in ((4, 12), (5, 100)):
        menge_ok, hz, kein_baum = _pruefungen(K.decode_falsch_groesstes, n)
        assert menge_ok and kein_baum == 0             # die Mengenprüfung allein sieht den Fehler NICHT
        assert hz == abw                               # Hin und zurück schon: 12 von 16 und 100 von 125 Codes


def test_fehler_b_ist_der_richtige_dekoder_auf_dem_umbenannten_code():
    n = 5
    for c in itertools.product(range(1, n + 1), repeat=n - 2):
        r = tuple(n + 1 - v for v in c)
        richtig = K.decode_definition(r, n)
        assert K.decode_falsch_groesstes(c, n) == norm((n + 1 - a, n + 1 - b) for a, b in richtig)

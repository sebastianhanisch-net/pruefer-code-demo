"""Beschriftete Bäume ohne Prüfer-Code: Aufzählung (Union-Find), Höhe, Formen und Automorphismen (Gegenprobe durch Probieren aller Umbenennungen), Zeichnung."""

import itertools
from math import comb, factorial

import pytest

import prc_baum as B
from conftest import H1_GRADE, H1_KANTEN, H1_N


def test_aufzaehlung_gibt_cayley_zahlen_ohne_pruefer():
    assert [len(B.alle_baeume(n)) for n in range(1, 8)] == [1, 1, 3, 16, 125, 1296, 16807]
    assert B.zaehle_baeume(6) == (comb(15, 5), 1296)


def test_ist_baum_findet_kreis_wald_und_schleife():
    assert B.ist_baum(H1_KANTEN, H1_N)
    assert not B.ist_baum([(1, 2), (2, 3), (1, 3)], 4)                 # Kreis, Knoten 4 fehlt
    assert not B.ist_baum([(1, 2), (3, 4)], 4)                          # zu wenig Kanten
    assert not B.ist_baum([(1, 2), (3, 4), (3, 4)], 4)                  # doppelte Kante / Kreis
    assert not B.ist_baum([(1, 2), (2, 2), (3, 4)], 4)                  # Schleife
    assert B.ist_baum([], 1)


def test_grade_und_hoehe_h1():
    assert B.grade(H1_KANTEN, H1_N) == H1_GRADE
    # ab Knoten 1: 1-3 (1), 3-2 und 3-4 (2), 4-5 und 4-6 (3)
    assert B.hoehe(H1_KANTEN, H1_N) == 3
    assert B.hoehe(H1_KANTEN, H1_N, wurzel=4) == 2
    assert B.hoehe(B.norm([(1, 2), (1, 3), (1, 4)]), 4) == 1
    assert B.hoehe(frozenset(), 1) == 0


def test_mittlere_hoehe_n3_n4_von_hand():
    """n = 3: Höhen 1, 2, 2 (Pfade 2-1-3, 1-2-3, 1-3-2 ab Knoten 1) -> 5/3; n = 4: 1 + 9 Bäume mit Höhe 2 + 6 mit Höhe 3 -> 37/16."""
    h3 = [B.hoehe(t, 3) for t in B.alle_baeume(3)]
    assert sorted(h3) == [1, 2, 2]
    h4 = [B.hoehe(t, 4) for t in B.alle_baeume(4)]
    assert (h4.count(1), h4.count(2), h4.count(3)) == (1, 9, 6)


@pytest.mark.parametrize("n,klassen", [(5, [5, 60, 60]), (6, [6, 90, 120, 360, 360, 360])])
def test_formen_klassengroessen_beschriftet(n, klassen):
    """Zahl der beschrifteten Bäume je Form = n!/|Aut| (Stern n, Pfad und Gabel je 60 bei n = 5)."""
    assert B.beschriftete_je_form(n) == sorted(klassen)
    assert sum(klassen) == n ** (n - 2)


def test_elf_formen_bei_n_7():
    k = B.beschriftete_je_form(7)
    assert len(k) == 11 and sum(k) == 16807


def _aut_probieren(kanten, n):
    es = set(kanten)
    return sum(1 for p in itertools.permutations(range(1, n + 1)) if all((min(p[a - 1], p[b - 1]), max(p[a - 1], p[b - 1])) in es for a, b in es))


def test_automorphismen_gegen_probieren_aller_umbenennungen():
    for n in (5, 6):
        gesehen = {}
        for t in B.alle_baeume(n):
            form, aut = B.form_und_automorphismen(t, n)
            if form not in gesehen:
                gesehen[form] = aut
                assert aut == _aut_probieren(t, n), (n, sorted(t))
        assert all(factorial(n) % a == 0 for a in gesehen.values())
    assert B.form_und_automorphismen(H1_KANTEN, H1_N)[1] == 8 and factorial(H1_N) // 8 == 90


def test_zeichen_layout_tiefe_senkrecht_und_blaetter_nebeneinander():
    x, y = B.zeichen_layout(H1_KANTEN, H1_N)
    assert y == {1: 0.0, 3: -1.0, 2: -2.0, 4: -2.0, 5: -3.0, 6: -3.0}
    blaetter = [v for v in range(1, H1_N + 1) if B.grade(H1_KANTEN, H1_N)[v - 1] == 1]
    assert len({x[v] for v in blaetter}) == len(blaetter)                  # kein Blatt auf dem Platz eines anderen
    assert x[4] == (x[5] + x[6]) / 2 and x[3] == (x[2] + x[4]) / 2         # Elternknoten mittig über den Kindern
    # große Bäume ohne Rekursionsfehler
    pfad = B.norm((i, i + 1) for i in range(1, 3000))
    xs, ys = B.zeichen_layout(pfad, 3000)
    assert ys[3000] == -2999.0 and len(xs) == 3000

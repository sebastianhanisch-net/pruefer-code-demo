"""Zählformeln gegen die Aufzählung aller Bäume (ohne Prüfer-Code), exakte mittlere Höhe, Chi-Quadrat-p-Wert gegen scipy, Kosten-Formeln gegen exakte Zustandsketten."""

import itertools
import math
from collections import Counter
from fractions import Fraction
from math import comb, factorial

import numpy as np
import pytest

import prc_zaehlen as Z
from prc_baum import alle_baeume, grade, hoehe


def test_cayley():
    assert [Z.cayley(n) for n in range(1, 8)] == [1, 1, 3, 16, 125, 1296, 16807]
    assert Z.cayley(8) == 262144 and Z.cayley(9) == 4782969


def test_anzahl_je_gradvektor_gegen_aufzaehlung_und_summe():
    for n in range(3, 8):
        je_vektor = Counter(tuple(grade(t, n)) for t in alle_baeume(n))
        assert all(Z.anzahl_baeume_gradvektor(d) == k for d, k in je_vektor.items())
        assert len(je_vektor) == Z.anzahl_gradvektoren(n) == comb(2 * n - 3, n - 1)
    assert [Z.anzahl_gradvektoren(n) for n in range(3, 9)] == [3, 10, 35, 126, 462, 1716]


def test_summe_der_formel_ueber_alle_gradvektoren_ist_cayley():
    for n in range(3, 10):
        total = 0
        for balken in itertools.combinations(range(2 * n - 3), n - 1):
            teile, vor = [], -1
            for b in balken:
                teile.append(b - vor - 1)
                vor = b
            teile.append(2 * n - 3 - vor - 1)
            total += Z.anzahl_baeume_gradvektor([t + 1 for t in teile])
        assert total == n ** (n - 2)


def test_gradvektor_handwerte_und_ungueltige():
    assert Z.anzahl_baeume_gradvektor([1, 1, 3, 3, 1, 1]) == 6 == factorial(4) // (2 * 2)
    assert Z.anzahl_baeume_gradvektor([1, 2, 2, 2, 1]) == 6                 # Pfad mit festen Enden bei n = 5
    assert Z.anzahl_baeume_gradvektor([1, 1, 4, 1, 1]) == 1                 # Stern mit fester Mitte
    assert Z.anzahl_baeume_gradvektor([1, 1, 1, 6, 1, 1, 1]) == 1
    assert Z.anzahl_baeume_gradvektor([1, 2, 2, 2, 2, 2, 1]) == 120
    assert Z.anzahl_baeume_gradvektor([2, 2, 2, 2, 2]) == 0                 # Summe 10 statt 8
    assert Z.anzahl_baeume_gradvektor([0, 1, 1, 1, 5]) == 0                 # Grad 0
    assert Z.anzahl_baeume_gradvektor([1]) == 0 and Z.anzahl_baeume_gradvektor([]) == 0


def test_blattzahl_verteilung_gegen_aufzaehlung():
    for n in range(3, 8):
        gezaehlt = Counter(sum(1 for g in grade(t, n) if g == 1) for t in alle_baeume(n))
        assert dict(gezaehlt) == Z.blattzahl_verteilung(n), n
        mittel = Fraction(sum(k * c for k, c in gezaehlt.items()), n ** (n - 2))
        assert mittel == Z.mittlere_blattzahl(n)
    assert Z.blattzahl_verteilung(5) == {2: 60, 3: 60, 4: 5}
    assert Z.mittlere_blattzahl(5) == Fraction(64, 25)
    assert Z.blattzahl_verteilung(2) == {2: 1}


def test_grad_eines_knotens_ist_eins_plus_binomial():
    for n in range(3, 8):
        gezaehlt = Counter(grade(t, n)[0] for t in alle_baeume(n))
        for g, p in Z.gradverteilung_knoten(n):
            assert Fraction(gezaehlt.get(g, 0), n ** (n - 2)) == p
        assert sum(p for _, p in Z.gradverteilung_knoten(n)) == 1


def test_mittlere_hoehe_exakt_gegen_aufzaehlung_bruchrechnung():
    erwartet = {3: Fraction(5, 3), 4: Fraction(37, 16), 5: Fraction(357, 125), 6: Fraction(4351, 1296), 7: Fraction(64243, 16807)}
    for n, bruch in erwartet.items():
        hs = [hoehe(t, n) for t in alle_baeume(n)]
        assert Fraction(sum(hs), len(hs)) == bruch
        assert Z.mittlere_hoehe_exakt(n) == pytest.approx(float(bruch), rel=1e-12)
    assert Z.mittlere_hoehe_exakt(8) == pytest.approx(1115899 / 262144, rel=1e-12)       # Aufzählung n = 8 (Tabelle der App, tools/prc_make_tables.py)
    assert Z.mittlere_hoehe_exakt(1) == 0.0 and Z.mittlere_hoehe_exakt(2) == 1.0


def test_mittlere_hoehe_exakt_grosse_n_bekannt_aus_unabhaengiger_rechnung():
    """Werte des Gegenlesens (andere Rechnung: eigener Code mit Ganzzahlen), n = 100 und 1000."""
    assert Z.mittlere_hoehe_exakt(100) == pytest.approx(21.7956, abs=5e-5)
    assert Z.mittlere_hoehe_exakt(1000) == pytest.approx(75.6075, abs=5e-5)


def test_chi2_sf_gegen_scipy():
    stats = pytest.importorskip("scipy.stats")
    for df in (1, 2, 5, 24, 124, 1295):
        for x in (0.01, 0.5, df * 0.5, df - 1, df, df + 5, df * 1.5, df * 3 + 10):
            assert Z.chi2_sf(x, df) == pytest.approx(stats.chi2.sf(x, df), rel=1e-8, abs=1e-300), (df, x)
    assert Z.chi2_sf(113.8, 124) == pytest.approx(0.734, abs=5e-4)
    assert Z.chi2_sf(0, 5) == 1.0


def test_chi2_statistik_von_hand():
    assert Z.chi2_statistik([10, 10, 10, 10], 10.0) == 0.0
    assert Z.chi2_statistik([12, 8, 10, 10], 10.0) == pytest.approx((4 + 4) / 10)


def _erwartung_kette(start, schritt):
    """Erwartete Zahl der Schritte bis zum Endzustand (lineares Gleichungssystem); `schritt` gibt Liste (Zustand, Wahrscheinlichkeit) oder None."""
    index, ordnung, zeilen, i = {start: 0}, [start], [], 0
    while i < len(ordnung):
        nxt = schritt(ordnung[i])
        zeile = []
        for t, p in nxt or []:
            if t not in index:
                index[t] = len(ordnung)
                ordnung.append(t)
            zeile.append((index[t], p))
        zeilen.append(zeile)
        i += 1
    m = len(ordnung)
    A, b = np.eye(m), np.zeros(m)
    for k, zeile in enumerate(zeilen):
        if zeile:
            b[k] = 1.0
            for j, p in zeile:
                A[k, j] -= p
    return np.linalg.solve(A, b)[0]


def test_aldous_broder_formel_gegen_exakte_zustandskette():
    for n in (3, 4, 5, 6):
        voll = (1 << n) - 1

        def schritt(s, n=n, voll=voll):
            aktuell, besucht = s
            if besucht == voll:
                return None
            return [((w, besucht | (1 << w)), 1.0 / (n - 1)) for w in range(n) if w != aktuell]

        assert _erwartung_kette((0, 1), schritt) == pytest.approx(Z.zufallszahlen_aldous_broder(n), abs=1e-9)
    assert Z.zufallszahlen_aldous_broder(4) == pytest.approx(5.5)           # 3 (1 + 1/2 + 1/3) von Hand


def test_wilson_formel_gegen_exakte_zustandskette():
    for n in (3, 4):
        def schritt(s, n=n):
            u, nxt, im_baum, i = s
            if u is None:
                return None
            out = []
            for w in range(n):
                if w == u:
                    continue
                nx = list(nxt)
                nx[u] = w
                if im_baum[w]:
                    tr, v = list(im_baum), i
                    while not tr[v]:
                        tr[v] = True
                        v = nx[v]
                    j = next((x for x in range(i + 1, n) if not tr[x]), None)
                    out.append(((None, (-1,) * n, tuple(tr), None) if j is None else (j, (-1,) * n, tuple(tr), j), 1.0 / (n - 1)))
                else:
                    out.append(((w, tuple(nx), im_baum, i), 1.0 / (n - 1)))
            return out

        start = (1, (-1,) * n, tuple([True] + [False] * (n - 1)), 1)
        assert _erwartung_kette(start, schritt) == pytest.approx(Z.zufallszahlen_wilson(n), abs=1e-9)
    assert Z.zufallszahlen_wilson(3) == pytest.approx(8 / 3)                 # von Hand: 2 Schritte bis zur Wurzel + (2/3)·1
    assert Z.zufallszahlen_pruefer(40) == 38 and Z.zufallszahlen_pruefer(2) == 0


def test_wilson_formel_gegen_kette_aus_baum_und_pfad_bis_n_6():
    """Zweite Kette mit kleinerem Zustand (Knoten im Baum, schleifengelöschter Pfad); deckt n = 3 bis 6 ab, die README und Erklärseite nennen. Knoten 0 ist die Wurzel."""
    for n in (3, 4, 5, 6):
        def schritt(s, n=n):
            baum, pfad = s
            if pfad is None:
                return None
            out = []
            for w in range(n):
                if w == pfad[-1]:
                    continue
                if w in baum:
                    neu = baum | set(pfad)
                    naechster = next(((v,) for v in range(1, n) if v not in neu), None)
                    out.append(((neu, naechster), 1.0 / (n - 1)))
                else:
                    out.append(((baum, pfad[: pfad.index(w) + 1] if w in pfad else pfad + (w,)), 1.0 / (n - 1)))
            return out

        assert _erwartung_kette((frozenset([0]), (1,)), schritt) == pytest.approx(Z.zufallszahlen_wilson(n), abs=1e-9)


def test_zeiger_und_naiv_formeln():
    assert Z.zeiger_zugriffe(6) == 27 and Z.naiv_zugriffe_stern(10_000) == 50_054_991
    assert math.isclose(Z.zufallszahlen_wilson(8), 12.25) and math.isclose(Z.zufallszahlen_aldous_broder(8), 18.15)

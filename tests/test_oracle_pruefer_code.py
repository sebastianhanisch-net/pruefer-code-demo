"""Orakel-Test pruefer-code-demo (ORACLE-PLAYBOOK): ein anderer Rechenweg als der der Demo.

Orakel 1: ein im Test selbst geschriebener, unabhängiger Kodierer und Dekoder (Blatt-Liste mit `sorted`, Rest des Codes als Zähler), nicht der der Demo.
Orakel 2: networkx (`from_prufer_sequence`, `to_prufer_sequence`, `nonisomorphic_trees`, Isomorphie-Zählung), 0-basiert, importorskip.
Orakel 3: die Aufzählung aller Kantenmengen mit Union-Find (`alle_baeume`), die den Prüfer-Code nicht benutzt.
Orakel 4: von Hand gerechnetes Handbeispiel H1 (tests/conftest.py)."""

import itertools
from collections import Counter
from math import factorial

import pytest

import prc_baum as B
import prc_codec as K
from conftest import H1_CODE, H1_KANTEN, H1_N


# ---------------------------------------------------------------------------------------------------------------------- Orakel 1: eigener Kodierer und Dekoder

def orakel_kodiere(kanten, n):
    nachbarn = {v: set() for v in range(1, n + 1)}
    for a, b in kanten:
        nachbarn[a].add(b)
        nachbarn[b].add(a)
    code = []
    while len(nachbarn) > 2:
        blatt = sorted(v for v, nb in nachbarn.items() if len(nb) == 1)[0]
        nachbar = next(iter(nachbarn[blatt]))
        code.append(nachbar)
        nachbarn[nachbar].discard(blatt)
        del nachbarn[blatt]
    return tuple(code)


def orakel_dekodiere(code, n):
    rest = Counter(code)
    kanten = set()
    entfernt = set()
    for i, c in enumerate(code):
        blatt = min(v for v in range(1, n + 1) if v not in entfernt and rest[v] == 0)
        kanten.add((min(blatt, c), max(blatt, c)))
        entfernt.add(blatt)
        rest[c] -= 1
    uebrig = [v for v in range(1, n + 1) if v not in entfernt]
    kanten.add((uebrig[0], uebrig[1]))
    return frozenset(kanten)


def test_orakel_selbst_am_handbeispiel_h1():
    assert orakel_kodiere(H1_KANTEN, H1_N) == H1_CODE
    assert orakel_dekodiere(H1_CODE, H1_N) == H1_KANTEN


def test_demo_gleich_orakel_fuer_alle_codes_bis_n_6_und_alle_baeume():
    for n in range(3, 7):
        for c in itertools.product(range(1, n + 1), repeat=n - 2):
            assert K.decode_zeiger(c, n)[0] == orakel_dekodiere(c, n), (n, c)
        for t in B.alle_baeume(n):
            assert K.codiere(t, n) == orakel_kodiere(t, n), (n, sorted(t))


def test_demo_gleich_orakel_bei_zufallscodes_n_20_bis_60():
    import random
    rng = random.Random(11)
    for n in (20, 33, 60):
        for _ in range(25):
            c = tuple(rng.randint(1, n) for _ in range(n - 2))
            assert K.decode_zeiger(c, n)[0] == K.decode_heap(c, n)[0] == orakel_dekodiere(c, n)


# ---------------------------------------------------------------------------------------------------------------------- Orakel 2: networkx

def test_networkx_dekodiert_und_kodiert_wie_die_demo():
    nx = pytest.importorskip("networkx")
    for n in (4, 5, 6):
        for c in itertools.product(range(1, n + 1), repeat=n - 2):
            g = nx.from_prufer_sequence([v - 1 for v in c])        # networkx zählt ab 0
            kanten = frozenset((min(a, b) + 1, max(a, b) + 1) for a, b in g.edges)
            assert kanten == K.decode_zeiger(c, n)[0], (n, c)
            assert tuple(v + 1 for v in nx.to_prufer_sequence(g)) == c


def test_networkx_handbeispiel_h1():
    nx = pytest.importorskip("networkx")
    g = nx.from_prufer_sequence([v - 1 for v in H1_CODE])
    assert frozenset((min(a, b) + 1, max(a, b) + 1) for a, b in g.edges) == H1_KANTEN


def test_zahl_der_formen_und_klassengroessen_gegen_networkx():
    nx = pytest.importorskip("networkx")
    erwartet_formen = {5: 3, 6: 6, 7: 11}
    for n, formen in erwartet_formen.items():
        baeume = list(nx.nonisomorphic_trees(n))
        assert len(baeume) == formen == len(B.beschriftete_je_form(n))
        groessen = []
        for t in baeume:
            aut = sum(1 for _ in nx.isomorphism.GraphMatcher(t, t).isomorphisms_iter())
            groessen.append(factorial(n) // aut)
        assert sorted(groessen) == B.beschriftete_je_form(n) and sum(groessen) == n ** (n - 2)


def test_hoehe_gegen_networkx_kuerzeste_wege():
    nx = pytest.importorskip("networkx")
    for t in itertools.islice(B.alle_baeume(6), 0, 1296, 7):
        g = nx.Graph(list(t))
        assert max(nx.single_source_shortest_path_length(g, 1).values()) == B.hoehe(t, 6)


# ---------------------------------------------------------------------------------------------------------------------- Orakel 3: Aufzählung

def test_aufzaehlung_menge_und_zahl_bis_n_7():
    for n in range(2, 8):
        wahr = B.alle_baeume(n)
        assert len(wahr) == n ** (n - 2)
        bilder = {K.decode_zeiger(c, n)[0] for c in itertools.product(range(1, n + 1), repeat=n - 2)}
        assert bilder == wahr


def test_grad_ist_eins_plus_haeufigkeit_fuer_alle_bis_n_6():
    for n in range(3, 7):
        for c in itertools.product(range(1, n + 1), repeat=n - 2):
            t = K.decode_zeiger(c, n)[0]
            zaehler = Counter(c)
            assert B.grade(t, n) == [1 + zaehler[v] for v in range(1, n + 1)]

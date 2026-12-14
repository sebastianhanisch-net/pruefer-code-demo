"""Beschriftete Bäume: Kantenmengen, Grade, Höhe, Aufzählung aller Bäume (ohne Prüfer-Code), Automorphismen und die Zeichnung (Tiefe senkrecht).

Konvention: Knoten heißen 1..n (wie in der Literatur), eine Kante ist ein Paar (kleinerer, größerer Knoten), ein Baum ist eine Menge (frozenset) von n-1 solchen Paaren.
Alles hier ist reines Python und kennt den Prüfer-Code nicht: `alle_baeume` ist die Wahrheit, gegen die der Decoder geprüft wird (Aufzählung aller
(n-1)-Kantenmengen mit Union-Find, keine Annahme über Bäume außer „n-1 Kanten und kein Kreis“)."""

import itertools
from collections import Counter
from math import factorial


def norm(kanten):
    """Kantenmenge mit (kleinerer, größerer) Knoten je Kante."""
    return frozenset((min(a, b), max(a, b)) for a, b in kanten)


def nachbarn(kanten, n):
    adj = {i: [] for i in range(1, n + 1)}
    for a, b in kanten:
        adj[a].append(b)
        adj[b].append(a)
    for v in adj:
        adj[v].sort()
    return adj


def grade(kanten, n):
    """Grad der Knoten 1..n als Liste (Index 0 gehört zu Knoten 1)."""
    d = [0] * (n + 1)
    for a, b in kanten:
        d[a] += 1
        d[b] += 1
    return d[1:]


def ist_baum(kanten, n):
    """n-1 Kanten, keine Schleife, kein Kreis (Union-Find); dann ist der Graph zusammenhängend."""
    if len(kanten) != n - 1:
        return False
    eltern = list(range(n + 1))

    def find(x):
        while eltern[x] != x:
            eltern[x] = eltern[eltern[x]]
            x = eltern[x]
        return x

    for a, b in kanten:
        if not (1 <= a <= n and 1 <= b <= n) or a == b:
            return False
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        eltern[ra] = rb
    return True


def hoehe(kanten, n, wurzel=1):
    """Höhe in Kanten ab der Wurzel (größte Zahl von Kanten auf einem Weg von der Wurzel; n = 1: 0)."""
    adj = nachbarn(kanten, n)
    abstand = {wurzel: 0}
    front = [wurzel]
    while front:
        neu = []
        for u in front:
            for w in adj[u]:
                if w not in abstand:
                    abstand[w] = abstand[u] + 1
                    neu.append(w)
        front = neu
    return max(abstand.values())


def tiefen(kanten, n, wurzel=1):
    """Tiefe (Kanten ab der Wurzel) und Elternknoten jedes Knotens: (tiefe, eltern)."""
    adj = nachbarn(kanten, n)
    tiefe = {wurzel: 0}
    eltern = {wurzel: 0}
    front = [wurzel]
    while front:
        neu = []
        for u in front:
            for w in adj[u]:
                if w not in tiefe:
                    tiefe[w] = tiefe[u] + 1
                    eltern[w] = u
                    neu.append(w)
        front = neu
    return tiefe, eltern


_WAHRHEIT = {}


def alle_baeume(n):
    """Alle beschrifteten Bäume auf n Knoten durch Aufzählung aller (n-1)-Kantenmengen des vollständigen Graphen (n <= 7 im Programm, n = 8 mit `zaehle_baeume`).

    Das ist die Wahrheit ohne Prüfer-Code: C(n(n-1)/2, n-1) Kantenmengen, jede mit Union-Find geprüft (n = 7: 54.264 Mengen, 16.807 Bäume)."""
    if n not in _WAHRHEIT:
        if n == 1:
            _WAHRHEIT[n] = {frozenset()}
        else:
            alle = list(itertools.combinations(range(1, n + 1), 2))
            _WAHRHEIT[n] = {frozenset(teil) for teil in itertools.combinations(alle, n - 1) if ist_baum(teil, n)}
    return _WAHRHEIT[n]


def zaehle_baeume(n):
    """Dieselbe Aufzählung, nur gezählt (für n = 8 ohne alle 262.144 Bäume zu halten); gibt (Kantenmengen, Bäume) zurück."""
    if n == 1:
        return 1, 1
    alle = list(itertools.combinations(range(1, n + 1), 2))
    mengen = baeume = 0
    for teil in itertools.combinations(alle, n - 1):
        mengen += 1
        if ist_baum(teil, n):
            baeume += 1
    return mengen, baeume


# ---------------------------------------------------------------------------------------------------------------------- Formen und Automorphismen

def _zentren(adj, n):
    grad = {i: len(adj[i]) for i in adj}
    schicht = [i for i in adj if grad[i] <= 1]
    rest = n
    while rest > 2:
        rest -= len(schicht)
        neu = []
        for u in schicht:
            for w in adj[u]:
                grad[w] -= 1
                if grad[w] == 1:
                    neu.append(w)
        schicht = neu
    return schicht


def form_und_automorphismen(kanten, n):
    """(Kanonform, |Aut|) eines Baums: Zentrum als Wurzel, Äste sortiert (AHU); |Aut| = Produkt über die Knoten von (Vielfachheiten gleicher Äste)!.

    Zwei Bäume haben genau dann dieselbe Form (sind bis auf die Namen der Knoten gleich), wenn ihre Kanonformen gleich sind; die Zahl der beschrifteten Bäume
    einer Form ist n!/|Aut|. Gedacht für die Brücke zur Beschriftung, nicht als Verfahren der Demo."""
    adj = nachbarn(kanten, n)
    if n == 1:
        return "()", 1
    zentren = _zentren(adj, n)

    def wurzel(v, vater):
        aeste = sorted((wurzel(w, v) for w in adj[v] if w != vater), key=lambda t: t[0])
        a = 1
        for _, x in aeste:
            a *= x
        for _, mult in Counter(s for s, _ in aeste).items():
            a *= factorial(mult)
        return "(" + "".join(s for s, _ in aeste) + ")", a

    if len(zentren) == 1:
        return wurzel(zentren[0], 0)
    c1, c2 = zentren
    s1, a1 = wurzel(c1, c2)
    s2, a2 = wurzel(c2, c1)
    return "|".join(sorted([s1, s2])), a1 * a2 * (2 if s1 == s2 else 1)


def beschriftete_je_form(n):
    """Zahl der beschrifteten Bäume je Form, aus der Aufzählung aller Bäume (n <= 7): sortierte Liste der Klassengrößen."""
    klassen = Counter(form_und_automorphismen(t, n)[0] for t in alle_baeume(n))
    return sorted(klassen.values())


# ---------------------------------------------------------------------------------------------------------------------- Zeichnung

def zeichen_layout(kanten, n, wurzel=1):
    """Koordinaten für die Zeichnung: Tiefe senkrecht (Wurzel oben, y = -Tiefe), Blätter nebeneinander, ein Elternknoten mittig über seinen Kindern.

    Gibt (x, y) als Wörterbücher Knoten -> Zahl zurück; ohne Rekursion (n bis einige Tausend)."""
    adj = nachbarn(kanten, n)
    kinder = {wurzel: []}
    tiefe = {wurzel: 0}
    reihenfolge = [wurzel]
    for u in reihenfolge:
        for w in adj[u]:
            if w not in tiefe:
                tiefe[w] = tiefe[u] + 1
                kinder[u].append(w)
                kinder[w] = []
                reihenfolge.append(w)
    x = {}
    naechster = 0.0
    # Tiefensuche in der Reihenfolge der Kinder: Blätter bekommen aufeinanderfolgende x-Werte
    stapel = [(wurzel, 0)]
    while stapel:
        v, i = stapel.pop()
        if not kinder[v]:
            x[v] = naechster
            naechster += 1.0
        elif i < len(kinder[v]):
            stapel.append((v, i + 1))
            stapel.append((kinder[v][i], 0))
        else:
            x[v] = (x[kinder[v][0]] + x[kinder[v][-1]]) / 2.0
    y = {v: -float(tiefe[v]) for v in tiefe}
    return x, y

"""Zufallsbäume auf dem vollständigen Graphen K_n: Prüfer-Sampler, Gradvektor-Sampler, Zufallsanhängen, Aldous-Broder und Wilson.

Gleichverteilt über alle n^(n-2) beschrifteten Bäume sind Prüfer, Aldous-Broder und Wilson (die zwei letzten laufen als eigene Kopien nur auf K_n, hier
nur für den Kostenvergleich und die Gegenprobe; die Verfahren auf beliebigen Netzen gehören `random-spanning-tree-demo`). Zufallsanhängen ist es nicht.
Alle Sampler geben (Kantenmenge, Zahl der Zufallszahlen) zurück; Zufallszahl = ein `below()` des SplitMix64 (nie Sekunden, nie Schritte anderer Art).
Beim Würfeln `below(m)` ist die Verzerrung höchstens 2m/2^64 (tests/test_sampler.py)."""

import itertools
from collections import Counter

import prc_codec as K
from prc_baum import norm
from prc_rng import MASK, SplitMix64

GAMMA = 0x9E3779B97F4A7C15


def mix_seed(*teile):
    """Zufalls-Seed aus Ganzzahlen: Start 0, je Teil SplitMix64(Zustand + (Teil + 1) * GAMMA).next_u64(); reihenfolgeabhängig, für jeden Teil verschieden."""
    zustand = 0
    for teil in teile:
        zustand = SplitMix64((zustand + (int(teil) + 1) * GAMMA) & MASK).next_u64()
    return zustand


def zufallscode(rng, n):
    """n-2 gleichverteilte Einträge aus 1..n (n >= 2)."""
    return tuple(rng.below(n) + 1 for _ in range(max(n - 2, 0)))


def pruefer_baum(rng, n):
    """Gleichverteilter beschrifteter Baum aus n-2 Würfen: (Kantenmenge, n-2)."""
    code = zufallscode(rng, n)
    return K.decode_zeiger(code, n)[0], len(code)


def gradvektor_baum(rng, d):
    """Gleichverteilter Baum unter allen mit dem Gradvektor d (Knoten i hat Grad d[i-1]): die Multimenge der Code-Einträge mischen (Fisher-Yates), dekodieren.

    Gibt (Kantenmenge, Code) zurück; d muss ein Gradvektor sein (Summe 2n-2, alle Einträge >= 1)."""
    n = len(d)
    eintraege = [v for v in range(1, n + 1) for _ in range(d[v - 1] - 1)]
    rng.shuffle(eintraege)
    code = tuple(eintraege)
    return K.decode_zeiger(code, n)[0], code


def anhaengen_baum(rng, n):
    """Zufallsanhängen: Knoten i = 2..n wählt gleichverteilt einen früheren Knoten als Elternknoten. NICHT gleichverteilt über die Bäume. (Kantenmenge, n-1)."""
    kanten = [(rng.below(i - 1) + 1, i) for i in range(2, n + 1)]
    return norm(kanten), max(n - 1, 0)


def anhaengen_alle(n):
    """Alle Elternvektoren des Zufallsanhängens (jeder gleich wahrscheinlich, (n-1)! Stück) und der Baum dazu: Liste der Kantenmengen."""
    return [norm((p, i) for i, p in zip(range(2, n + 1), eltern)) for eltern in itertools.product(*[range(1, i) for i in range(2, n + 1)])]


def aldous_broder(rng, n):
    """Aldous-Broder auf K_n: Irrfahrt ab Knoten 1, die erste Ankunft an einem Knoten fügt die Kante hinzu. Zufallszahlen = Schritte der Irrfahrt (der feste Start zählt nicht)."""
    besucht = [False] * (n + 1)
    besucht[1] = True
    zahl = 1
    kanten = []
    aktuell = 1
    wuerfe = 0
    while zahl < n:
        r = rng.below(n - 1) + 1
        nxt = r if r < aktuell else r + 1
        wuerfe += 1
        if not besucht[nxt]:
            besucht[nxt] = True
            zahl += 1
            kanten.append((aktuell, nxt))
        aktuell = nxt
    return norm(kanten), wuerfe


def wilson(rng, n):
    """Wilson auf K_n mit fester Wurzel 1: Irrfahrt ab jedem noch nicht aufgenommenen Knoten (in der Reihenfolge 2..n) bis zum Baum, Schleifen gelöscht. Zufallszahlen = Schritte."""
    im_baum = [False] * (n + 1)
    im_baum[1] = True
    nach = [0] * (n + 1)
    kanten = []
    wuerfe = 0
    for i in range(2, n + 1):
        u = i
        while not im_baum[u]:
            r = rng.below(n - 1) + 1
            v = r if r < u else r + 1
            nach[u] = v
            wuerfe += 1
            u = v
        u = i
        while not im_baum[u]:
            im_baum[u] = True
            kanten.append((u, nach[u]))
            u = nach[u]
    return norm(kanten), wuerfe


SAMPLER = {
    "Prüfer": pruefer_baum,
    "Aldous-Broder": aldous_broder,
    "Wilson": wilson,
}


def haeufigkeiten(sampler, rng, n, ziehungen, baeume):
    """Häufigkeit je Baum (Wörterbuch Baum -> Zahl) über `ziehungen` Ziehungen; `baeume` ist die Menge aller Bäume zur Kontrolle (jede Ziehung muss ein Baum sein)."""
    z = Counter()
    for _ in range(ziehungen):
        t, _ = sampler(rng, n)
        if t not in baeume:
            raise AssertionError("der Sampler hat keinen Baum geliefert")
        z[t] += 1
    return z

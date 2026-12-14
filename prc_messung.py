"""Messungen an Zufallsbäumen: Stichproben mit Summen (exakt in ganzen Zahlen), Chi-Quadrat-Läufe, Kosten der Dekoder.

Alle Zähler sind ganze Zahlen (Bäume, Zufallszahlen, Höhe in Kanten, Blätter, Grad von Knoten 1): Mittel und Standardfehler entstehen erst aus den Summen, damit eine
neu gerechnete Tabelle auf jeder Plattform dieselben Zahlen gibt. Zähleinheit je Größe:
* Zufallszahl: ein `below()` des SplitMix64 (je Verfahren auf K_n, fester Start bzw. feste Wurzel Knoten 1).
* Höhe: Kanten auf dem längsten Weg ab Knoten 1; Blätter: Knoten vom Grad 1; Grad: von Knoten 1.
* Zugriffe auf das Gradfeld und Heap-Vergleiche: siehe prc_codec."""

import math
from collections import Counter

import prc_codec as K
import prc_sampler as S
import prc_zaehlen as Z
from prc_baum import alle_baeume
from prc_rng import SplitMix64

GENERATOREN = {
    "Prüfer": S.pruefer_baum,
    "Aldous-Broder": S.aldous_broder,
    "Wilson": S.wilson,
    "Zufallsanhängen": S.anhaengen_baum,
}


def merkmale(kanten, n):
    """(Höhe in Kanten ab Knoten 1, Zahl der Blätter, Grad von Knoten 1) eines Baums; schnelle Fassung ohne Sortieren der Nachbarlisten."""
    adj = [[] for _ in range(n + 1)]
    for a, b in kanten:
        adj[a].append(b)
        adj[b].append(a)
    blaetter = sum(1 for v in range(1, n + 1) if len(adj[v]) == 1)
    tiefe = [-1] * (n + 1)
    tiefe[1] = 0
    front = [1]
    hoehe = 0
    while front:
        neu = []
        for u in front:
            for w in adj[u]:
                if tiefe[w] < 0:
                    tiefe[w] = tiefe[u] + 1
                    neu.append(w)
        if neu:
            hoehe += 1
        front = neu
    return hoehe, blaetter, len(adj[1])


def stichprobe(generator, n, baeume, seed, merkmale_zaehlen=True):
    """Zieht `baeume` Bäume mit dem Verfahren `generator` und gibt die ganzzahligen Summen zurück (Wörterbuch, JSON-fähig).

    Schlüssel: baeume, n, wuerfe/wuerfe2 (Summe und Summe der Quadrate der Zufallszahlen je Baum), hoehe/hoehe2, blaetter/blaetter2, grad1/grad1_2 sowie die
    Häufigkeiten grad1_hist und blatt_hist (Wörterbücher Wert -> Zahl)."""
    rng = SplitMix64(seed)
    f = GENERATOREN[generator]
    s = {"baeume": baeume, "n": n, "wuerfe": 0, "wuerfe2": 0, "hoehe": 0, "hoehe2": 0, "blaetter": 0, "blaetter2": 0, "grad1": 0, "grad1_2": 0}
    gh, bh = Counter(), Counter()
    for _ in range(baeume):
        kanten, w = f(rng, n)
        s["wuerfe"] += w
        s["wuerfe2"] += w * w
        if merkmale_zaehlen:
            h, b, g = merkmale(kanten, n)
            s["hoehe"] += h
            s["hoehe2"] += h * h
            s["blaetter"] += b
            s["blaetter2"] += b * b
            s["grad1"] += g
            s["grad1_2"] += g * g
            gh[g] += 1
            bh[b] += 1
    s["grad1_hist"] = {str(k): v for k, v in sorted(gh.items())}
    s["blatt_hist"] = {str(k): v for k, v in sorted(bh.items())}
    return s


def mittel_se(summe, summe2, m):
    """Mittel und Standardfehler des Mittels aus Summe und Summe der Quadrate (ganze Zahlen) von m Werten; m >= 2."""
    if m < 2:
        return summe / max(m, 1), float("nan")
    mittel = summe / m
    var = (m * summe2 - summe * summe) / (m * (m - 1))
    return mittel, math.sqrt(max(var, 0.0) / m)


def z_wert(mittel, se, erwartet):
    """(Mittel - Erwartung) / Standardfehler; bei Standardfehler 0 ist z = 0 bei Gleichheit und sonst unendlich."""
    if se == 0:
        return 0.0 if abs(mittel - erwartet) < 1e-12 else math.copysign(math.inf, mittel - erwartet)
    return (mittel - erwartet) / se


def erwartungen(n):
    """Exakte Erwartung gleichverteilter beschrifteter Bäume (n >= 3): Grad von Knoten 1, Blattzahl, Höhe ab Knoten 1."""
    return {
        "grad1": 1.0 + (n - 2) / n,
        "blaetter": float(Z.mittlere_blattzahl(n)),
        "hoehe": Z.mittlere_hoehe_exakt(n),
    }


def chi_lauf(generator, n, ziehungen, seed):
    """Zieht `ziehungen` Bäume, zählt die Häufigkeit jedes der n^(n-2) Bäume und gibt (Chi-Quadrat, p-Wert, kleinste, größte Häufigkeit) zurück."""
    baeume = alle_baeume(n)
    rng = SplitMix64(seed)
    z = S.haeufigkeiten(GENERATOREN[generator], rng, n, ziehungen, baeume)
    zahlen = [z.get(t, 0) for t in baeume]
    erwartet = ziehungen / len(baeume)
    chi = Z.chi2_statistik(zahlen, erwartet)
    return chi, Z.chi2_sf(chi, len(baeume) - 1), min(zahlen), max(zahlen)


def zufallscodes(n, anzahl, seed):
    rng = SplitMix64(seed)
    return [S.zufallscode(rng, n) for _ in range(anzahl)]


def dekoder_kosten(code, n):
    """Kosten aller drei Dekoder für einen Code (je in ihrer Einheit) und ob sie denselben Baum liefern: (naiv, zeiger, heap, gleich, hin_zurueck)."""
    if n <= 300:
        k1, naiv = K.decode_naiv(code, n)
    else:
        k1, naiv = K.decode_naiv_schnell(code, n)
    k2, zeiger = K.decode_zeiger(code, n)
    k3, heap = K.decode_heap(code, n)
    return naiv, zeiger, heap, (k1 == k2 == k3), K.codiere(k2, n) == tuple(code)

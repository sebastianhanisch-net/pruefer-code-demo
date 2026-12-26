"""Zählen: Formeln für beschriftete Bäume und die exakte mittlere Höhe, ohne einen Baum zu erzeugen.

* Cayley: n^(n-2) beschriftete Bäume (Cayley 1889, genannt nach Paulden und Smith 2007; bis n = 8 gegen die Aufzählung geprüft).
* Gradvektor (d_1..d_n): (n-2)! / prod (d_i - 1)! Bäume (Folgerung aus dem Prüfer-Code: Knoten i steht (d_i - 1)-mal im Code).
* Blattzahl: C(n,k) * S(n-2, n-k) * (n-k)! Bäume mit genau k Blättern (S: Stirling-Zahl zweiter Art; Blätter sind die im Code fehlenden Knoten; gegen die Aufzählung geprüft).
* Grad eines festen Knotens: 1 + Binomial(n-2, 1/n) (Folgerung aus dem Code).
* Höhe ab Knoten 1 (Kanten): exakt aus R_h(x) = x * exp(R_(h-1)(x)), R_0 = x, den erzeugenden Funktionen der Wurzelbäume mit Höhe höchstens h (eigene
  Rechnung, gegen die Aufzählung für n = 3 bis 8 geprüft; kein Baum wird erzeugt).
* p-Wert des Chi-Quadrat-Tests aus der regularisierten unvollständigen Gammafunktion (ohne scipy; Test gegen `scipy.stats.chi2.sf`).
* Zufallszahlen je Baum auf dem vollständigen Graphen: Prüfer n-2, Aldous-Broder (n-1) * H_(n-1), Wilson 2 (n-1)^2 / n (beide Formeln für kleine n über die
  Zustandsketten exakt gelöst, tests/test_zaehlen.py; die für Aldous-Broder folgt für alle n aus den Wartezeiten auf den nächsten neuen Knoten)."""

import math
from fractions import Fraction
from math import comb, factorial

import numpy as np


def cayley(n):
    """Zahl der beschrifteten Bäume auf n Knoten (n >= 1)."""
    return 1 if n <= 1 else n ** (n - 2)


def anzahl_baeume_gradvektor(d):
    """Zahl der beschrifteten Bäume mit dem Gradvektor d (Länge n, Knoten i hat Grad d[i]); 0, wenn d kein Gradvektor eines Baums ist."""
    n = len(d)
    if n < 2 or any(x < 1 for x in d) or sum(d) != 2 * n - 2:
        return 0
    nenner = 1
    for x in d:
        nenner *= factorial(x - 1)
    return factorial(n - 2) // nenner


def anzahl_gradvektoren(n):
    """Zahl der Gradvektoren von Bäumen auf n Knoten: C(2n-3, n-1) (Kompositionen von n-2 in n Summanden)."""
    return comb(2 * n - 3, n - 1)


def stirling2(n, k):
    """Stirling-Zahl zweiter Art S(n, k) (Partitionen einer n-Menge in k nichtleere Blöcke)."""
    if n == k:
        return 1
    if k == 0 or k > n:
        return 0
    tab = [[0] * (k + 1) for _ in range(n + 1)]
    tab[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, min(i, k) + 1):
            tab[i][j] = j * tab[i - 1][j] + tab[i - 1][j - 1]
    return tab[n][k]


def blattzahl_verteilung(n):
    """Bäume mit genau k Blättern als Wörterbuch k -> Anzahl (n >= 3), exakt."""
    if n == 2:
        return {2: 1}
    return {k: comb(n, k) * stirling2(n - 2, n - k) * factorial(n - k) for k in range(2, n)}


def mittlere_blattzahl(n):
    """Erwartete Blattzahl eines gleichverteilten beschrifteten Baums: n (1 - 1/n)^(n-2) (exakter Bruch, n >= 3)."""
    return n * Fraction(n - 1, n) ** (n - 2)


def gradverteilung_knoten(n):
    """Verteilung des Grads eines festen Knotens: 1 + Binomial(n-2, 1/n) als Liste (Grad, Wahrscheinlichkeit) mit exakten Brüchen."""
    return [(1 + j, comb(n - 2, j) * Fraction(1, n) ** j * Fraction(n - 1, n) ** (n - 2 - j)) for j in range(0, n - 1)]


def _exp_reihe(a):
    """exp der Potenzreihe a (a[0] = 0) bis zur Länge von a: e_k = (1/k) sum_j j a_j e_(k-j); alle Terme sind nichtnegativ (stabil)."""
    n = len(a)
    ja = np.arange(n) * a
    e = np.zeros(n)
    e[0] = 1.0
    for k in range(1, n):
        e[k] = np.dot(ja[1 : k + 1], e[:k][::-1]) / k
    return e


def mittlere_hoehe_exakt(n):
    """Erwartete Höhe (Kanten) eines gleichverteilten beschrifteten Baums ab einem festen Knoten, exakt in Gleitkomma (n >= 1).

    Höhe ab Knoten 1 eines gleichverteilten beschrifteten Baums = Höhe eines gleichverteilten Wurzelbaums auf n beschrifteten Knoten. Mit
    P(H <= h) = n! [x^n] R_h(x) / n^(n-1) und E[H] = sum_(h >= 0) P(H > h). Die Koeffizienten wachsen wie e^k; gerechnet wird mit R_h(x/e)
    (Koeffizienten ~ k^(-3/2)), damit nichts überläuft."""
    if n <= 1:
        return 0.0
    e = math.e
    a = np.zeros(n + 1)
    a[1] = 1.0 / e
    log_faktor = n + math.lgamma(n + 1) - (n - 1) * math.log(n)
    mittel = 0.0
    for h in range(0, n):
        p = float(a[n]) * math.exp(log_faktor)       # P(H <= h)
        rest = 1.0 - p
        if rest < 1e-13:
            break
        mittel += rest
        neu = np.zeros(n + 1)
        neu[1:] = _exp_reihe(a)[:-1] / e              # R_(h+1)(x/e) = (x/e) exp(R_h(x/e))
        a = neu
    return mittel


# ---------------------------------------------------------------------------------------------------------------------- Chi-Quadrat

def _gamma_p_reihe(a, x):
    """Regularisierte untere unvollständige Gammafunktion P(a, x) per Reihe (x < a + 1)."""
    term = 1.0 / a
    summe = term
    ap = a
    for _ in range(100000):
        ap += 1.0
        term *= x / ap
        summe += term
        if abs(term) < abs(summe) * 1e-16:
            break
    return summe * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gamma_q_kettenbruch(a, x):
    """Regularisierte obere unvollständige Gammafunktion Q(a, x) per Kettenbruch (Lentz, x >= a + 1)."""
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 100000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-16:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi2_sf(x, df):
    """p-Wert: Wahrscheinlichkeit, dass Chi-Quadrat mit df Freiheitsgraden mindestens x ist (x >= 0, df >= 1)."""
    if x <= 0.0:
        return 1.0
    a = df / 2.0
    xx = x / 2.0
    if xx < a + 1.0:
        return max(0.0, 1.0 - _gamma_p_reihe(a, xx))
    return _gamma_q_kettenbruch(a, xx)


def chi2_statistik(haeufigkeiten, erwartet):
    """Chi-Quadrat-Statistik sum (beobachtet - erwartet)^2 / erwartet über alle Klassen (gleiche Erwartung je Klasse)."""
    return sum((h - erwartet) ** 2 for h in haeufigkeiten) / erwartet


# ---------------------------------------------------------------------------------------------------------------------- Kosten auf dem vollständigen Graphen

def harmonisch(m):
    return sum(1.0 / j for j in range(1, m + 1))


def zufallszahlen_pruefer(n):
    """Zufallszahlen je Baum beim Prüfer-Sampler: n - 2."""
    return max(n - 2, 0)


def zufallszahlen_aldous_broder(n):
    """Erwartete Zufallszahlen je Baum bei Aldous-Broder auf dem vollständigen Graphen (fester Start): (n-1) H_(n-1)."""
    return (n - 1) * harmonisch(n - 1)


def zufallszahlen_wilson(n):
    """Erwartete Zufallszahlen je Baum bei Wilson auf dem vollständigen Graphen (feste Wurzel): 2 (n-1)^2 / n."""
    return 2.0 * (n - 1) ** 2 / n


def zeiger_zugriffe(n):
    """Zugriffe des Zeiger-Dekoders auf das Gradfeld: 6n - 9 (n >= 2; geprüft für alle Codes n <= 8, kein Beweis für alle n)."""
    return 6 * n - 9


def naiv_zugriffe_stern(n):
    """Zugriffe des naiven Dekoders beim Stern-Code (n, n, ..., n): n^2/2 + 5,5 n - 9 (n >= 3), gezählt exakt."""
    return (n * n + 11 * n - 18) // 2

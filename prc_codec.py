"""Prüfer-Code: Kodieren, Dekodieren (vier Fassungen) und die Schritt-Tabelle.

Konvention: Knoten 1..n, der Code (englisch Prüfer sequence) ist ein Tupel der Länge n-2 mit Einträgen in 1..n. Kodieren: n-2-mal das kleinste Blatt
(Grad 1) entfernen und seinen Nachbarn notieren. Dekodieren: Schritt i verbindet den kleinsten Knoten, der weder entfernt wurde noch im Rest des Codes
steht, mit dem i-ten Eintrag; zuletzt die zwei übrigen Knoten.

Zähleinheiten der Dekoder (nie vermischt, nie gegeneinander außer naiv und Zeiger):
* `decode_naiv`, `decode_zeiger`: Zugriffe auf das Gradfeld = Lesen oder Schreiben eines Eintrags; die Abfrage direkt nach einem Abziehen desselben Eintrags zählt nicht extra.
* `decode_heap`: Vergleiche zweier Heap-Einträge (eigene Einheit, nicht mit den Zugriffen vergleichbar).
Alle vier Dekoder geben dieselbe Kantenmenge zurück (tests/test_codec.py)."""

import heapq
import re

import numpy as np

from prc_baum import norm

MAX_EINTRAEGE = 400


def pruefe_code(code, n):
    """Wirft ValueError (deutsche Meldung), wenn `code` für n Knoten kein Prüfer-Code ist: falsche Länge oder ein Eintrag außerhalb 1..n."""
    if n < 1:
        raise ValueError("n muss mindestens 1 sein")
    soll = max(n - 2, 0)
    if len(code) != soll:
        raise ValueError(f"Der Code für n = {n} hat genau {soll} Einträge, eingegeben sind {len(code)}.")
    for v in code:
        if not isinstance(v, (int, np.integer)) or not 1 <= v <= n:
            raise ValueError(f"Eintrag {v} liegt nicht in 1..{n}.")


def parse_code(text, n):
    """Text wie „3, 3, 4, 4“ (Trenner Komma, Strichpunkt oder Leerzeichen) -> Tupel von ganzen Zahlen, geprüft mit `pruefe_code`."""
    teile = [t for t in re.split(r"[,;\s]+", text.strip()) if t]
    if len(teile) > MAX_EINTRAEGE:
        raise ValueError(f"Zu viele Einträge (höchstens {MAX_EINTRAEGE}).")
    werte = []
    for t in teile:
        try:
            werte.append(int(t))
        except ValueError:
            raise ValueError(f"„{t}“ ist keine ganze Zahl.") from None
    code = tuple(werte)
    pruefe_code(code, n)
    return code


def gradvektor(code, n):
    """Grad jedes Knotens 1..n im Baum des Codes: 1 + Häufigkeit des Knotens im Code."""
    d = [1] * (n + 1)
    for v in code:
        d[v] += 1
    return d[1:]


def codiere(kanten, n):
    """Prüfer-Code eines Baums (n-2 Mal das kleinste Blatt entfernen, den Nachbarn notieren), mit einem Heap der Blätter in O(n log n)."""
    if n <= 2:
        return ()
    nachbar = [set() for _ in range(n + 1)]
    for a, b in kanten:
        nachbar[a].add(b)
        nachbar[b].add(a)
    blaetter = [i for i in range(1, n + 1) if len(nachbar[i]) == 1]
    heapq.heapify(blaetter)
    code = []
    for _ in range(n - 2):
        blatt = heapq.heappop(blaetter)
        (nb,) = nachbar[blatt]
        code.append(nb)
        nachbar[nb].discard(blatt)
        nachbar[blatt].clear()
        if len(nachbar[nb]) == 1:
            heapq.heappush(blaetter, nb)
    return tuple(code)


def decode_definition(code, n):
    """Dekodieren wörtlich nach der Definition (Mengen, quadratisch): Referenz für die Tests und Quelle der Schritt-Tabelle."""
    if n == 1:
        return frozenset()
    pruefe_code(code, n)
    benutzt = set()
    kanten = []
    for i, v in enumerate(code):
        rest = set(code[i:])
        blatt = min(x for x in range(1, n + 1) if x not in benutzt and x not in rest)
        kanten.append((blatt, v))
        benutzt.add(blatt)
    uebrig = [x for x in range(1, n + 1) if x not in benutzt]
    kanten.append((uebrig[0], uebrig[1]))
    return norm(kanten)


def decode_naiv(code, n):
    """Lehrbuchfassung: das kleinste Blatt jedes Mal von vorn suchen. Gibt (Kanten, Zugriffe auf das Gradfeld) zurück."""
    if n == 1:
        return frozenset(), 0
    pruefe_code(code, n)
    zugriffe = n
    deg = [1] * (n + 1)
    for v in code:
        deg[v] += 1
        zugriffe += 2
    kanten = []
    for v in code:
        i = 1
        while True:
            zugriffe += 1
            if deg[i] == 1:
                break
            i += 1
        kanten.append((i, v))
        deg[i] = 0
        deg[v] -= 1
        zugriffe += 3
    rest = []
    for i in range(1, n + 1):
        zugriffe += 1
        if deg[i] == 1:
            rest.append(i)
    kanten.append((rest[0], rest[1]))
    return norm(kanten), zugriffe


def decode_naiv_schnell(code, n):
    """Dieselbe naive Fassung mit numpy für große n: die Suche nach dem ersten Blatt ist ein `argmax`, gezählt wird wie in `decode_naiv` (Position + 1 je Suchlauf).

    Gleichheit mit `decode_naiv` (Kanten und Zugriffe) ist in tests/test_codec.py geprüft."""
    if n == 1:
        return frozenset(), 0
    pruefe_code(code, n)
    zugriffe = n + 2 * len(code)
    deg = np.ones(n + 1, dtype=np.int64)
    deg[0] = 0
    for v in code:
        deg[v] += 1
    kanten = []
    for v in code:
        i = int(np.argmax(deg == 1))
        zugriffe += i + 3
        kanten.append((i, v))
        deg[i] = 0
        deg[v] -= 1
    zugriffe += n
    rest = np.flatnonzero(deg == 1)
    kanten.append((int(rest[0]), int(rest[1])))
    return norm(kanten), zugriffe


def decode_zeiger(code, n):
    """Zeigerfassung: ein Zeiger läuft nur aufwärts, ein neues Blatt unterhalb des Zeigers wird sofort weiterverwendet. Gibt (Kanten, Zugriffe auf das Gradfeld) zurück.

    Bekanntes Verfahren (Quelle nur Lesestufe S: Paulden und Smith 2007), hier selbst umgesetzt; die Zählung am Handbeispiel (3,3,4,4): 27 Zugriffe = 6n-9."""
    if n == 1:
        return frozenset(), 0
    pruefe_code(code, n)
    zugriffe = n
    deg = [1] * (n + 2)
    for v in code:
        deg[v] += 1
        zugriffe += 2
    zeiger = 1
    zugriffe += 1
    while deg[zeiger] != 1:
        zeiger += 1
        zugriffe += 1
    blatt = zeiger
    kanten = []
    for v in code:
        kanten.append((blatt, v))
        deg[v] -= 1
        zugriffe += 2
        if deg[v] == 1 and v < zeiger:
            blatt = v
        else:
            zeiger += 1
            zugriffe += 1
            while deg[zeiger] != 1:
                zeiger += 1
                zugriffe += 1
            blatt = zeiger
    kanten.append((blatt, n))
    return norm(kanten), zugriffe


class _Zaehlschluessel:
    """Heap-Eintrag, der jeden Vergleich zählt (Einheit der Heap-Fassung)."""

    __slots__ = ("wert", "zaehler")

    def __init__(self, wert, zaehler):
        self.wert = wert
        self.zaehler = zaehler

    def __lt__(self, other):
        self.zaehler[0] += 1
        return self.wert < other.wert


def decode_heap(code, n):
    """Heap der Blätter statt Zeiger. Gibt (Kanten, Vergleiche zweier Heap-Einträge) zurück (andere Einheit als die Zugriffe)."""
    if n == 1:
        return frozenset(), 0
    pruefe_code(code, n)
    z = [0]
    deg = [1] * (n + 1)
    for v in code:
        deg[v] += 1
    heap = [_Zaehlschluessel(i, z) for i in range(1, n + 1) if deg[i] == 1]
    heapq.heapify(heap)
    kanten = []
    for v in code:
        blatt = heapq.heappop(heap).wert
        kanten.append((blatt, v))
        deg[v] -= 1
        if deg[v] == 1:
            heapq.heappush(heap, _Zaehlschluessel(v, z))
    a = heapq.heappop(heap).wert
    b = heapq.heappop(heap).wert
    kanten.append((a, b))
    return norm(kanten), z[0]


def decode(code, n):
    """Kantenmenge des Baums zum Code (Zeigerfassung)."""
    return decode_zeiger(code, n)[0]


def schritt_tabelle(code, n):
    """Zeilen der Schritt-Tabelle des Dekodierens: je Schritt der Eintrag, der Rest des Codes, der kleinste freie Knoten (weder entfernt noch im Rest) und die Kante.

    Die letzte Zeile verbindet die zwei übrigen Knoten. Wörtlich nach der Definition, ohne Gradfeld."""
    if n < 2:
        return []
    zeilen = []
    benutzt = set()
    for i, v in enumerate(code):
        rest = code[i:]
        blatt = min(x for x in range(1, n + 1) if x not in benutzt and x not in set(rest))
        zeilen.append({"schritt": i + 1, "eintrag": v, "rest": tuple(rest), "blatt": blatt, "kante": (min(blatt, v), max(blatt, v))})
        benutzt.add(blatt)
    uebrig = [x for x in range(1, n + 1) if x not in benutzt]
    zeilen.append({"schritt": len(code) + 1, "eintrag": None, "rest": (), "blatt": uebrig[0], "kante": (uebrig[0], uebrig[1])})
    return zeilen


def decode_falsch_groesstes(code, n):
    """ABSICHTLICH FALSCH (Lehrbeispiel, nur für die Falle „zwei Prüfungen“): nimmt das größte statt das kleinste freie Blatt.

    Er ist der richtige Decoder, angewendet auf den umbenannten Code (i -> n+1-i) mit anschließend zurückbenanntem Baum, liefert also trotzdem jeden Baum
    genau einmal: die Mengenprüfung findet den Fehler nicht; encode(decode(c)) = c scheitert (tests/test_codec.py)."""
    if n == 1:
        return frozenset()
    pruefe_code(code, n)
    benutzt = set()
    kanten = []
    for i, v in enumerate(code):
        rest = set(code[i:])
        blatt = max(x for x in range(1, n + 1) if x not in benutzt and x not in rest)
        kanten.append((blatt, v))
        benutzt.add(blatt)
    uebrig = [x for x in range(1, n + 1) if x not in benutzt]
    kanten.append((uebrig[0], uebrig[1]))
    return norm(kanten)

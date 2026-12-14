"""Erzeugt die eingefrorenen Messtabellen `prc_eingefroren.json` neu; mit `--check` rechnet es die kleinen Zellen neu und vergleicht.

Aufruf (aus dem Demo-Ordner; Python des Test-venv, jeder Aufruf mit `< /dev/null`, `OMP_NUM_THREADS=1`):
  python tools/prc_make_tables.py            # alles rechnen (einige Minuten), schreibt prc_eingefroren.json und gibt GESAMT aus
  python tools/prc_make_tables.py --check    # nur die kleinen Zellen neu rechnen und mit der Datei vergleichen (Sekunden)

ENTSCHEIDUNGSREGELN VOR DEM LAUF (Messreihe REIHE_TABELLEN = 200391; je Tabelle und Zelle ein eigener Zufalls-Seed `mix_seed(REIHE, Tabelle, ...)`, nichts wird abgestimmt):
* Zähleinheiten: Zufallszahlen = `below()`-Aufrufe je Baum (Prüfer n-2, Aldous-Broder und Wilson = Schritte auf K_n, fester Start bzw. feste Wurzel 1);
  Höhe in Kanten ab Knoten 1; Grad von Knoten 1; Blätter = Knoten vom Grad 1; Zugriffe auf das Gradfeld (naiv, Zeiger) und Heap-Vergleiche getrennt.
* Zeilen „Stichprobe gegen exakt“ (Höhe, Blätter, Grad von Knoten 1; Zufallszahlen gegen Formel): ein Wert gilt als abweichend bei |z| >= 3 (z = (Mittel - Erwartung) / SE).
  Erwartet bei richtigen Verfahren: höchstens 1 von etwa 70 Werten (0,27 % je Wert); jede Abweichung wird im Bericht genannt, nicht weggestimmt.
* Chi-Quadrat-Reihe: n = 5, 125.000 Ziehungen je Lauf, 20 Zufalls-Seeds je Verfahren, VORAB festgelegt (Seed-Nummer 0..19); gezählt wird, in wie vielen Läufen p < 0,05 liegt.
  Erwartung bei einem richtigen Sampler: 1 von 20 (Binomial(20; 0,05): 0 Läufe in 36 % der Reihen, 4 oder mehr in 2,6 %); Zufallsanhängen muss in allen 20 Läufen p < 0,001 haben.
* Prüfungen (zählen als Prüfungen, jede Verletzung ist ein Fehler): n^(n-2) Bäume durch Aufzählung; Decoder-Menge gleich Aufzählung; encode(decode(c)) = c; alle vier Dekoder
  geben denselben Baum; jeder gezogene Baum ist ein Baum; die Zugriffe des Zeigers sind 6n - 9 in jedem Lauf (Abweichung ist ein Befund, kein Fehler: sie wird gezählt)."""

import argparse
import json
import math
import sys
import time
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import prc_codec as K  # noqa: E402
import prc_constants as C  # noqa: E402
import prc_messung as M  # noqa: E402
import prc_sampler as S  # noqa: E402
import prc_zaehlen as Z  # noqa: E402
from prc_baum import ist_baum  # noqa: E402

DATEI = Path(__file__).resolve().parent.parent / "prc_eingefroren.json"
R = C.REIHE_TABELLEN
ENUM_N = tuple(range(2, 9))
HOEHE_N = {10: 20000, 30: 10000, 100: 4000, 300: 3000, 1000: 2000, 3000: 1500, 10000: 2000}
KURVE_N = (3, 4, 5, 6, 7, 8, 10, 15, 20, 30, 50, 70, 100, 150, 200, 300, 500, 700, 1000, 2000, 3000, 10000)
KOSTEN_N = {8: 20000, 40: 10000, 100: 4000, 300: 3000, 1000: 1000}
KOSTEN_VERFAHREN = ("Prüfer", "Wilson", "Aldous-Broder")
CHI_N, CHI_ZIEHUNGEN, CHI_SEEDS = 5, 125000, 20
CHI_VERFAHREN = ("Prüfer", "Wilson", "Aldous-Broder", "Zufallsanhängen")
DEKODER_N = {10: 30, 30: 30, 100: 30, 300: 30, 1000: 30, 3000: 15, 10000: 10}
CHECK_MAX = 100          # --check rechnet nur Zellen mit n <= CHECK_MAX neu (Dekoder bis 300)
CHECK_CHI_SEEDS = 3


class Zaehler:
    def __init__(self):
        self.n = 0
        self.fehler = 0
        self.abweichungen = []
        self.meldungen = []

    def pruefe(self, ok, text):
        self.n += 1
        if not ok:
            self.fehler += 1
            if len(self.meldungen) < 30:
                self.meldungen.append(text)

    def abweichung(self, text):
        self.abweichungen.append(text)


def enumeration(n, z):
    """Aufzählung aller (n-1)-Kantenmengen (Union-Find) gegen alle n^(n-2) Codes (Decoder, Hin und zurück, Zugriffe des Zeigers)."""
    alle = list(combinations(range(1, n + 1), 2))
    idx = {e: i for i, e in enumerate(alle)}
    mengen = 0
    wahrheit = set()
    for teil in combinations(range(len(alle)), n - 1):
        mengen += 1
        if ist_baum([alle[i] for i in teil], n):
            wahrheit.add(sum(1 << i for i in teil))
    baeume = len(wahrheit)
    codes = 1 if n <= 2 else n ** (n - 2)
    z.pruefe(baeume == Z.cayley(n), f"n={n}: Aufzählung {baeume} != n^(n-2)")
    gefunden = set()
    hin_zurueck = 0
    zmin, zmax = None, None
    from itertools import product
    for c in product(range(1, n + 1), repeat=max(n - 2, 0)):
        kanten, zug = K.decode_zeiger(c, n)
        gefunden.add(sum(1 << idx[e] for e in kanten))
        hin_zurueck += int(K.codiere(kanten, n) == c)
        zmin = zug if zmin is None else min(zmin, zug)
        zmax = zug if zmax is None else max(zmax, zug)
    z.pruefe(gefunden == wahrheit, f"n={n}: Decoder-Menge != Aufzählung")
    z.pruefe(hin_zurueck == codes, f"n={n}: Hin und zurück {hin_zurueck} von {codes}")
    z.pruefe(zmin == zmax == 6 * n - 9, f"n={n}: Zeiger-Zugriffe {zmin}..{zmax} != {6 * n - 9}")
    return {"n": n, "mengen": mengen, "baeume": baeume, "codes": codes, "decoder_verschieden": len(gefunden), "menge_gleich": gefunden == wahrheit,
            "hin_zurueck": hin_zurueck, "zeiger_min": zmin, "zeiger_max": zmax}


def zeile_hoehe(n, baeume, z):
    s = M.stichprobe("Prüfer", n, baeume, S.mix_seed(R, 1, n))
    ex = M.erwartungen(n)
    s["exakt"] = ex
    for name, summe, summe2 in (("hoehe", "hoehe", "hoehe2"), ("blaetter", "blaetter", "blaetter2"), ("grad1", "grad1", "grad1_2")):
        m, se = M.mittel_se(s[summe], s[summe2], baeume)
        zz = M.z_wert(m, se, ex[name])
        z.pruefe(math.isfinite(zz), f"Höhe-Tabelle n={n} {name}: z nicht endlich")
        if abs(zz) >= C.Z_SCHWELLE:
            z.abweichung(f"Höhe-Tabelle n={n} {name}: z = {zz:.2f}")
    m, se = M.mittel_se(s["wuerfe"], s["wuerfe2"], baeume)
    z.pruefe(m == n - 2 and se == 0, f"Prüfer n={n}: Zufallszahlen != n-2")
    return s


def zeile_kosten(n, baeume, z):
    zeile = {"n": n, "baeume": baeume}
    for j, name in enumerate(KOSTEN_VERFAHREN):
        s = M.stichprobe(name, n, baeume, S.mix_seed(R, 2, j, n), merkmale_zaehlen=False)
        formel = {"Prüfer": Z.zufallszahlen_pruefer, "Wilson": Z.zufallszahlen_wilson, "Aldous-Broder": Z.zufallszahlen_aldous_broder}[name](n)
        m, se = M.mittel_se(s["wuerfe"], s["wuerfe2"], baeume)
        zz = M.z_wert(m, se, formel)
        z.pruefe(math.isfinite(zz), f"Kosten-Tabelle n={n} {name}: z nicht endlich")
        if abs(zz) >= C.Z_SCHWELLE:
            z.abweichung(f"Kosten-Tabelle n={n} {name}: z = {zz:.2f}")
        zeile[name] = {"wuerfe": s["wuerfe"], "wuerfe2": s["wuerfe2"], "formel": formel}
    return zeile


def chi_reihe(verfahren, seeds, z):
    laeufe = []
    for s in range(seeds):
        chi, p, kleinste, groesste = M.chi_lauf(verfahren, CHI_N, CHI_ZIEHUNGEN, S.mix_seed(R, 3, CHI_VERFAHREN.index(verfahren), s))
        laeufe.append({"seed_nr": s, "chi2": chi, "p": p, "min": kleinste, "max": groesste})
        z.pruefe(0.0 <= p <= 1.0, f"Chi-Quadrat {verfahren} Seed {s}: p außerhalb [0, 1]")
    return laeufe


def zeile_dekoder(n, codes, z):
    zufall = M.zufallscodes(n, codes, S.mix_seed(R, 4, n))
    stern = tuple([n] * (n - 2))
    pfad = tuple(range(2, n))
    zeile = {"n": n, "codes": codes}

    def lauf(cs):
        naiv = zeiger = heap = 0
        zmin, zmax = None, None
        for c in cs:
            a, b, h, gleich, hz = M.dekoder_kosten(c, n)
            z.pruefe(gleich and hz, f"Dekoder n={n}: Bäume verschieden oder Hin und zurück falsch")
            if n <= 300:
                k1, a1 = K.decode_naiv(c, n)
                k2, a2 = K.decode_naiv_schnell(c, n)
                z.pruefe(k1 == k2 and a1 == a2, f"naiv wörtlich gegen schnell n={n}")
            naiv += a
            zeiger += b
            heap += h
            zmin = b if zmin is None else min(zmin, b)
            zmax = b if zmax is None else max(zmax, b)
        return naiv, zeiger, heap, zmin, zmax

    naiv, zeiger, heap, zmin, zmax = lauf(zufall)
    zeile.update({"naiv": naiv, "zeiger": zeiger, "heap": heap, "zeiger_min": zmin, "zeiger_max": zmax})
    if zmin != 6 * n - 9 or zmax != 6 * n - 9:
        z.abweichung(f"Zeiger-Zugriffe n={n}: {zmin}..{zmax} statt {6 * n - 9}")
    for name, c in (("stern", stern), ("pfad", pfad)):
        a, b, h, zmin, zmax = lauf([c])
        zeile[name] = {"naiv": a, "zeiger": b, "heap": h}
    return zeile


def kurve(n):
    h = Z.mittlere_hoehe_exakt(n)
    return {"n": n, "hoehe_exakt": h, "quotient": h / math.sqrt(2 * math.pi * n)}


def rechne(check):
    z = Zaehler()
    t0 = time.time()
    tab = {"meta": {}}
    print("Aufzählung ...", flush=True)
    tab["enumeration"] = [enumeration(n, z) for n in ENUM_N if not check or n <= 7]
    print(f"  {time.time() - t0:.0f} s; Höhe-Tabelle ...", flush=True)
    tab["hoehe"] = [zeile_hoehe(n, m, z) for n, m in HOEHE_N.items() if not check or n <= CHECK_MAX]
    print(f"  {time.time() - t0:.0f} s; Kurve ...", flush=True)
    tab["kurve"] = [kurve(n) for n in KURVE_N if not check or n <= 300]
    print(f"  {time.time() - t0:.0f} s; Kosten ...", flush=True)
    tab["kosten"] = [zeile_kosten(n, m, z) for n, m in KOSTEN_N.items() if not check or n <= CHECK_MAX]
    print(f"  {time.time() - t0:.0f} s; Chi-Quadrat ...", flush=True)
    tab["chi"] = {"n": CHI_N, "ziehungen": CHI_ZIEHUNGEN, "seeds": CHECK_CHI_SEEDS if check else CHI_SEEDS,
                  "laeufe": {v: chi_reihe(v, CHECK_CHI_SEEDS if check else CHI_SEEDS, z) for v in CHI_VERFAHREN}}
    print(f"  {time.time() - t0:.0f} s; Dekoder ...", flush=True)
    tab["dekoder"] = [zeile_dekoder(n, m, z) for n, m in DEKODER_N.items() if not check or n <= 300]
    tab["meta"] = {"reihe": R, "pruefungen": z.n, "fehler": z.fehler, "abweichungen_z3": z.abweichungen}
    print(f"  {time.time() - t0:.0f} s", flush=True)
    return tab, z


def gleich(a, b, pfad=""):
    """Vergleicht rekursiv; ganze Zahlen exakt, Gleitkommazahlen mit relativer Toleranz 1e-9 (BLAS-Reihenfolge der Höhenreihe), Rest exakt. Gibt Liste der Abweichungen zurück."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out.append(f"{pfad}/{k}: nur in einer Seite")
            else:
                out += gleich(a[k], b[k], f"{pfad}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{pfad}: Länge {len(a)} gegen {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += gleich(x, y, f"{pfad}[{i}]")
        return out
    if isinstance(a, float) or isinstance(b, float):
        ok = math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
        return [] if ok else [f"{pfad}: {a} gegen {b}"]
    return [] if a == b else [f"{pfad}: {a} gegen {b}"]


def teilmenge(tab, neu):
    """Aus der vollen Datei nur die Zellen, die `neu` (Check-Lauf) enthält."""
    out = {}
    out["enumeration"] = [x for x in tab["enumeration"] if x["n"] in {y["n"] for y in neu["enumeration"]}]
    out["hoehe"] = [x for x in tab["hoehe"] if x["n"] in {y["n"] for y in neu["hoehe"]}]
    out["kurve"] = [x for x in tab["kurve"] if x["n"] in {y["n"] for y in neu["kurve"]}]
    out["kosten"] = [x for x in tab["kosten"] if x["n"] in {y["n"] for y in neu["kosten"]}]
    out["dekoder"] = [x for x in tab["dekoder"] if x["n"] in {y["n"] for y in neu["dekoder"]}]
    out["chi"] = {"n": tab["chi"]["n"], "ziehungen": tab["chi"]["ziehungen"], "seeds": CHECK_CHI_SEEDS,
                  "laeufe": {v: tab["chi"]["laeufe"][v][:CHECK_CHI_SEEDS] for v in tab["chi"]["laeufe"]}}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="kleine Zellen neu rechnen und mit der Datei vergleichen")
    args = ap.parse_args()
    tab, z = rechne(args.check)
    if args.check:
        alt = json.loads(DATEI.read_text(encoding="utf-8"))
        neu = {k: v for k, v in tab.items() if k != "meta"}
        diffs = gleich(teilmenge(alt, neu), neu)
        print(f"GESAMT: {z.n} Prüfungen, {z.fehler} Fehler (davon {len(diffs)} abweichende Zeilen gegen die Datei)")
        for d in diffs[:20] + z.meldungen[:20]:
            print("  ", d)
        sys.exit(1 if z.fehler or diffs else 0)
    DATEI.write_text(json.dumps(tab, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"GESAMT: {z.n} Prüfungen, {z.fehler} Fehler; Abweichungen |z| >= {C.Z_SCHWELLE}: {len(z.abweichungen)}")
    for m in z.meldungen + z.abweichungen:
        print("  ", m)
    sys.exit(1 if z.fehler else 0)


if __name__ == "__main__":
    main()

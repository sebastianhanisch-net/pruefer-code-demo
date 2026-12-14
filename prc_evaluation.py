"""Auswertung: Kennzahlen je Abschnitt der App und die Verdikte (reine Funktionen `verdict_*(...) -> (Art, Text)`; die App ruft `getattr(st, Art)(Text)`).

Abschnitte: 1 Code und Baum (Aufzählung gegen Decoder), 2 Gradvektor, 3 Zufallsbaum aus n-2 Würfen (und die Falle Chi-Quadrat), 4 Zufallsanhängen,
5 Höhe, 6 Kosten. Zahlen in Texten entstehen aus der Rechnung (f-Strings) oder stehen in tests/test_claims.py."""

import itertools
import math
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import comb, factorial

import prc_codec as K
import prc_constants as C
import prc_messung as M
import prc_sampler as S
import prc_tabellen as T
import prc_zaehlen as Z
from prc_baum import alle_baeume, form_und_automorphismen, grade, norm
from prc_rng import SplitMix64


# ---------------------------------------------------------------------------------------------------------------------- Zahlen deutsch formatieren

def dz(x, stellen=2):
    """Zahl mit Dezimalkomma und Tausenderpunkt (14,3 / 1.296)."""
    s = f"{x:,.{stellen}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def ganz(n):
    return f"{int(n):,}".replace(",", ".")


def prozent(x, stellen=1):
    return dz(100.0 * x, stellen) + " %"


@dataclass(frozen=True)
class Settings:
    n: int = C.DEFAULT_N
    code: str = C.DEFAULT_CODE
    seed: int = C.DEFAULT_SEED
    grad: str = C.DEFAULT_GRAD
    generator: str = C.DEFAULT_GENERATOR
    n_zb: int = C.DEFAULT_N_ZB
    baeume_zb: int = C.DEFAULT_BAEUME
    n_anh: int = C.DEFAULT_N_ANH
    n_hoehe: int = C.DEFAULT_N_HOEHE
    n_kosten: int = C.DEFAULT_N_KOSTEN


# ====================================================================================================================== 1 Code und Baum

@lru_cache(maxsize=8)
def aufzaehlung(n):
    """Aufzählung gegen Decoder, live für n <= 7 (n = 8 steht eingefroren in der Tabelle): Kantenmengen, Bäume, Decoder-Menge, Hin und zurück."""
    wahr = alle_baeume(n)
    codes = list(itertools.product(range(1, n + 1), repeat=max(n - 2, 0)))
    gefunden = set()
    hin_zurueck = 0
    for c in codes:
        t = K.decode_zeiger(c, n)[0]
        gefunden.add(t)
        hin_zurueck += int(K.codiere(t, n) == c)
    return {"n": n, "mengen": comb(n * (n - 1) // 2, n - 1), "baeume": len(wahr), "codes": len(codes), "decoder_verschieden": len(gefunden),
            "menge_gleich": gefunden == wahr, "hin_zurueck": hin_zurueck}


def aufzaehlung_fakten(n):
    """Live (n <= 7) oder aus der eingefrorenen Tabelle (n = 8); sonst None."""
    if n <= C.ENUM_MAX_LIVE:
        return aufzaehlung(n)
    if n == 8:
        z = T.zeile(T.lade()["enumeration"], 8)
        return {k: z[k] for k in ("n", "mengen", "baeume", "codes", "decoder_verschieden", "menge_gleich", "hin_zurueck")}
    return None


@lru_cache(maxsize=32)
def zufallscodes_geprueft(n, seed, anzahl=200):
    """Anzahl der Zufallscodes (von `anzahl`), für die alle drei Dekoder denselben Baum geben und encode(decode(c)) = c gilt (für n > 8, ohne Aufzählung)."""
    gut = 0
    for c in M.zufallscodes(n, anzahl, S.mix_seed(C.REIHE_APP, 9, seed, n)):
        k1 = K.decode_definition(c, n)
        k2 = K.decode_zeiger(c, n)[0]
        k3 = K.decode_heap(c, n)[0]
        gut += int(k1 == k2 == k3 and K.codiere(k2, n) == c)
    return gut, anzahl


@dataclass(frozen=True)
class CodeAnalyse:
    ok: bool
    fehler: str
    n: int
    code: tuple = ()
    quelle: str = ""
    kanten: frozenset = frozenset()
    tabelle: tuple = ()
    grade: tuple = ()
    hin_zurueck: bool = False
    naiv: int = 0
    zeiger: int = 0
    heap: int = 0
    aut: int = 0
    codes_form: int = 0
    umbenannt_code: tuple = ()
    umbenannt_anders: bool = False


def analyse_code(n, code_text, seed):
    """Code (eingegeben oder aus dem Zufalls-Seed) -> Baum, Schritt-Tabelle, Rückweg, Kosten der drei Dekoder, Form und Umbenennung."""
    if code_text.strip():
        try:
            code = K.parse_code(code_text, n)
        except ValueError as e:
            return CodeAnalyse(False, str(e), n)
        quelle = "eingegeben"
    else:
        code = M.zufallscodes(n, 1, S.mix_seed(C.REIHE_APP, 1, seed, n))[0]
        quelle = "Zufall"
    kanten = K.decode_zeiger(code, n)[0]
    _, naiv = K.decode_naiv(code, n)
    _, zeiger = K.decode_zeiger(code, n)
    _, heap = K.decode_heap(code, n)
    _, aut = form_und_automorphismen(kanten, n)
    umb = norm((n + 1 - a, n + 1 - b) for a, b in kanten)
    umb_code = K.codiere(umb, n)
    return CodeAnalyse(True, "", n, code, quelle, kanten, tuple(K.schritt_tabelle(code, n)), tuple(grade(kanten, n)), K.codiere(kanten, n) == code,
                       naiv, zeiger, heap, aut, factorial(n) // aut, umb_code, umb_code != code)


def verdict_code(a, fakten, zufall=None):
    """Verdikt Abschnitt 1. `fakten`: Aufzählung (live oder eingefroren) oder None; `zufall`: (gut, anzahl) der geprüften Zufallscodes für n > 8."""
    if not a.ok:
        return "error", a.fehler
    n = a.n
    hz = "ja" if a.hin_zurueck else "NEIN"
    if fakten is not None:
        alles = (fakten["menge_gleich"] and fakten["decoder_verschieden"] == fakten["baeume"] == Z.cayley(n)
                 and fakten["hin_zurueck"] == fakten["codes"])
        text = (f"Aufzählung aller {ganz(fakten['mengen'])} Kantenmengen mit {n - 1} Kanten ergibt {ganz(fakten['baeume'])} Bäume (n^(n−2) = {ganz(Z.cayley(n))}). "
                f"Der Decoder macht aus den {ganz(fakten['codes'])} Codes {ganz(fakten['decoder_verschieden'])} verschiedene Bäume, genau diese Menge "
                f"({'gleich' if fakten['menge_gleich'] else 'NICHT gleich'}); encode(decode(c)) = c in {ganz(fakten['hin_zurueck'])} von {ganz(fakten['codes'])} Codes. "
                f"Dieser Code: Hin und zurück {hz}.")
        return ("success" if alles and a.hin_zurueck else "error"), text
    gut, anzahl = zufall if zufall else (0, 0)
    text = (f"Für n = {n} gibt es {ganz(Z.cayley(n))} Bäume; aufgezählt ist die Menge hier nur bis n = 8 (n = 8 eingefroren: {ganz(Z.cayley(8))} Bäume). "
            f"Geprüft wird bei n = {n} stattdessen: Hin und zurück für diesen Code {hz}; bei {anzahl} Zufallscodes geben Definition, Zeiger und Heap denselben Baum "
            f"und encode(decode(c)) = c in {gut} von {anzahl}.")
    return ("info" if a.hin_zurueck and gut == anzahl else "error"), text


def falscher_decoder_befund(n):
    """Der absichtlich falsche Decoder (größtes statt kleinstes Blatt): (Zahl der Bäume, Menge gleich der Aufzählung, Codes mit encode(decode(c)) != c, Codes)."""
    wahr = alle_baeume(n)
    codes = list(itertools.product(range(1, n + 1), repeat=n - 2))
    bilder = {K.decode_falsch_groesstes(c, n) for c in codes}
    abweichend = sum(1 for c in codes if K.codiere(K.decode_falsch_groesstes(c, n), n) != c)
    return len(bilder), bilder == wahr, abweichend, len(codes)


def verdict_falscher_decoder(n):
    baeume, gleich, abw, codes = falscher_decoder_befund(n)
    return ("info",
            f"Ein absichtlich falscher Decoder (er nimmt das größte statt das kleinste freie Blatt) liefert bei n = {n} {baeume} Bäume, "
            f"{'genau die Menge der Aufzählung' if gleich else 'eine andere Menge als die Aufzählung'}: die Mengenprüfung allein sieht den Fehler nicht. "
            f"Hin und zurück scheitert bei {abw} von {codes} Codes.")


# ====================================================================================================================== 2 Gradvektor

def verschiedene_anordnungen(eintraege):
    """Alle verschiedenen Anordnungen einer Multimenge (Liste), ohne Doppelte zu erzeugen (Zähler je Wert)."""
    zaehler = Counter(eintraege)
    werte = sorted(zaehler)
    laenge = len(eintraege)
    aktuell = []

    def rec():
        if len(aktuell) == laenge:
            yield tuple(aktuell)
            return
        for w in werte:
            if zaehler[w]:
                zaehler[w] -= 1
                aktuell.append(w)
                yield from rec()
                aktuell.pop()
                zaehler[w] += 1

    yield from rec()


def parse_grad(text):
    """Gradvektor aus Text; (Vektor, Fehlertext)."""
    teile = [t for t in text.replace(";", ",").replace(" ", ",").split(",") if t]
    try:
        d = tuple(int(t) for t in teile)
    except ValueError:
        return (), "Der Gradvektor besteht aus ganzen Zahlen, durch Komma getrennt."
    if len(d) < 2:
        return (), "Ein Gradvektor braucht mindestens 2 Einträge (n >= 2)."
    if len(d) > C.GRAD_N_MAX:
        return (), f"Höchstens {C.GRAD_N_MAX} Knoten (Einträge)."
    return d, ""


@dataclass(frozen=True)
class GradAnalyse:
    fehler: str
    d: tuple = ()
    gueltig: bool = False
    grund: str = ""
    anzahl: int = 0
    aufzaehlung: int | None = None
    aufzaehlung_art: str = ""
    ziehungen: int = 0
    verschiedene: int = 0
    haeufigkeiten: tuple = ()      # je Baum (absteigend), nur wenn anzahl <= 130
    erwartet: float = 0.0
    sd: float = 0.0
    grade_stimmen: bool = True
    beispiel: frozenset = frozenset()


def _grund_ungueltig(d):
    n = len(d)
    if any(x < 1 for x in d):
        return "Ein Knoten hat Grad < 1: in einem Baum hat jeder Knoten mindestens einen Nachbarn."
    if sum(d) != 2 * n - 2:
        return f"Die Summe der Grade ist {sum(d)}, ein Baum mit {n} Knoten hat {n - 1} Kanten und die Gradsumme 2n − 2 = {2 * n - 2}."
    return ""


def analyse_grad(text, seed):
    d, fehler = parse_grad(text)
    if fehler:
        return GradAnalyse(fehler)
    n = len(d)
    grund = _grund_ungueltig(d)
    if grund:
        return GradAnalyse("", d, False, grund, 0)
    anzahl = Z.anzahl_baeume_gradvektor(d)
    aufz, art = None, ""
    if n <= C.ENUM_MAX_LIVE:
        aufz = sum(1 for t in alle_baeume(n) if tuple(grade(t, n)) == d)
        art = "Kantenmengen"
    elif anzahl <= C.GRAD_ENUM_MAX:
        eintraege = [v for v in range(1, n + 1) for _ in range(d[v - 1] - 1)]
        aufz = len({K.decode_zeiger(c, n)[0] for c in verschiedene_anordnungen(eintraege)})
        art = "Codes"
    rng = SplitMix64(S.mix_seed(C.REIHE_APP, 2, seed, n))
    zaehler = Counter()
    stimmt = True
    beispiel = frozenset()
    for i in range(C.GRAD_ZIEHUNGEN):
        t, _ = S.gradvektor_baum(rng, d)
        stimmt = stimmt and tuple(grade(t, n)) == d
        zaehler[t] += 1
        if i == 0:
            beispiel = t
    p = 1.0 / anzahl
    erw = C.GRAD_ZIEHUNGEN * p
    sd = math.sqrt(C.GRAD_ZIEHUNGEN * p * (1 - p))
    haeufig = tuple(sorted(zaehler.values(), reverse=True)) if anzahl <= 130 else ()
    if anzahl <= 130:
        haeufig = haeufig + (0,) * (anzahl - len(haeufig))
    return GradAnalyse("", d, True, "", anzahl, aufz, art, C.GRAD_ZIEHUNGEN, len(zaehler), haeufig, erw, sd, stimmt, beispiel)


def verdict_grad(a):
    """Verdikt Abschnitt 2: Formel, Aufzählung, Ziehungen."""
    if a.fehler:
        return "error", a.fehler
    vec = "(" + ", ".join(str(x) for x in a.d) + ")"
    n = len(a.d)
    if not a.gueltig:
        return "warning", f"Zu {vec} gibt es 0 Bäume. {a.grund}"
    wie = {"Kantenmengen": "die Aufzählung aller Kantenmengen", "Codes": "die Aufzählung über alle verschiedenen Anordnungen der Code-Einträge (setzt die Bijektion voraus)"}
    teile = [f"Zu {vec} gibt es {ganz(a.anzahl)} {'Baum' if a.anzahl == 1 else 'Bäume'} ((n−2)! geteilt durch das Produkt der (dᵢ−1)! mit n = {n})"]
    if a.aufzaehlung is not None:
        teile.append(f"{wie[a.aufzaehlung_art]} findet {ganz(a.aufzaehlung)}")
    kind = "success"
    if a.aufzaehlung is not None and a.aufzaehlung != a.anzahl:
        kind = "error"
    if not a.grade_stimmen:
        kind = "error"
        teile.append("MINDESTENS EIN gezogener Baum hat einen anderen Gradvektor")
    if a.anzahl == 1:
        teile.append(f"alle {C.GRAD_ZIEHUNGEN} Ziehungen liefern denselben Baum: kein Spielraum, das Mischen ändert nichts")
        return ("info" if kind == "success" else kind), "; ".join(teile) + "."
    if a.anzahl <= 130:
        teile.append(f"in {C.GRAD_ZIEHUNGEN} Ziehungen kam jeder Baum im Mittel {dz(a.erwartet, 1)}-mal vor (Standardabweichung {dz(a.sd, 1)} bei Gleichverteilung), "
                     f"gezogen wurden {a.verschiedene} verschiedene Bäume, die Häufigkeiten liegen zwischen {min(a.haeufigkeiten)} und {max(a.haeufigkeiten)}")
    else:
        teile.append(f"in {C.GRAD_ZIEHUNGEN} Ziehungen kamen {a.verschiedene} verschiedene Bäume vor (bei so vielen Bäumen ist fast jede Ziehung neu)")
    return kind, "; ".join(teile) + "."


# ====================================================================================================================== 3 Zufallsbaum und Falle Chi-Quadrat

@dataclass(frozen=True)
class ZufallsAnalyse:
    generator: str
    n: int
    baeume: int
    wuerfe_mittel: float
    kennzahlen: tuple          # (name, mittel, se, exakt, z)
    grad_hist: dict
    grad_exakt: dict           # Grad -> erwartete Häufigkeit
    blatt_hist: dict
    blatt_exakt: dict          # Blätter -> erwartete Häufigkeit (leer bei n > 200)


def analyse_zufallsbaum(generator, n, baeume, seed):
    s = M.stichprobe(generator, n, baeume, S.mix_seed(C.REIHE_APP, 3, seed, C.GENERATOREN.index(generator), n))
    ex = M.erwartungen(n)
    kz = []
    for name, a, b in (("Grad von Knoten 1", "grad1", "grad1_2"), ("Blätter", "blaetter", "blaetter2"), ("Höhe", "hoehe", "hoehe2")):
        key = {"Grad von Knoten 1": "grad1", "Blätter": "blaetter", "Höhe": "hoehe"}[name]
        m, se = M.mittel_se(s[a], s[b], baeume)
        kz.append((name, m, se, ex[key], M.z_wert(m, se, ex[key])))
    grad_exakt = {g: baeume * float(p) for g, p in Z.gradverteilung_knoten(n)}
    bl = Z.blattzahl_verteilung(n)
    ges = Z.cayley(n)
    blatt_exakt = {k: baeume * v / ges for k, v in bl.items()}
    return ZufallsAnalyse(generator, n, baeume, s["wuerfe"] / baeume, tuple(kz), {int(k): v for k, v in s["grad1_hist"].items()},
                          grad_exakt, {int(k): v for k, v in s["blatt_hist"].items()}, blatt_exakt)


def verdict_zufallsbaum(a):
    zs = ", ".join(f"{name} z = {dz(z, 2)}" for name, _, _, _, z in a.kennzahlen)
    kopf = f"{a.generator}, n = {a.n}, {ganz(a.baeume)} Bäume, im Mittel {dz(a.wuerfe_mittel, 1)} Zufallszahlen je Baum: "
    zmax = max(abs(z) for *_, z in a.kennzahlen)
    if zmax < C.Z_SCHWELLE:
        return "success", (kopf + f"{zs}. Alle drei Werte liegen unter |z| = {dz(C.Z_SCHWELLE, 0)}: kein Unterschied zu gleichverteilten Bäumen feststellbar "
                           f"(das beweist die Gleichverteilung nicht, es zeigt nur, dass diese drei Größen bei dieser Stichprobe nicht abweichen).")
    return "warning", kopf + f"{zs}. Mindestens ein Wert liegt bei |z| ≥ {dz(C.Z_SCHWELLE, 0)}: die Bäume dieses Verfahrens sind hier nicht gleichverteilt (oder die Stichprobe ist ein seltener Ausreißer)."


def chi_zusammenfassung(tab=None):
    """Je Verfahren: Läufe, Läufe mit p < 0,05, kleinstes p, Median p, größtes p (aus der eingefrorenen Reihe)."""
    tab = tab or T.lade()["chi"]
    out = {}
    for v, laeufe in tab["laeufe"].items():
        ps = sorted(r["p"] for r in laeufe)
        out[v] = {"laeufe": len(ps), "unter_005": sum(1 for p in ps if p < 0.05), "unter_0001": sum(1 for p in ps if p < 0.001), "kleinstes": ps[0],
                  "median": (ps[len(ps) // 2 - 1] + ps[len(ps) // 2]) / 2 if len(ps) % 2 == 0 else ps[len(ps) // 2], "groesstes": ps[-1]}
    return out


def binomial_wahrscheinlichkeit(k, m=20, p=0.05):
    return comb(m, k) * p**k * (1 - p) ** (m - k)


def verdict_chi(tab=None):
    tab = tab or T.lade()["chi"]
    z = chi_zusammenfassung(tab)
    richtig = ["Prüfer", "Wilson", "Aldous-Broder"]
    teile = [f"{v}: {z[v]['unter_005']} von {z[v]['laeufe']} (kleinstes p = {dz(z[v]['kleinstes'], 3)})" for v in richtig]
    m = tab["seeds"]
    p0 = binomial_wahrscheinlichkeit(0, m)
    p1 = binomial_wahrscheinlichkeit(1, m)
    text = (f"Chi-Quadrat-Test auf Gleichverteilung, n = {tab['n']}, {ganz(tab['ziehungen'])} Ziehungen je Lauf, {m} vorab festgelegte Zufalls-Seeds je Verfahren. "
            f"Läufe mit p < 0,05: " + "; ".join(teile) + f". Zufallsanhängen: {z['Zufallsanhängen']['unter_0001']} von {z['Zufallsanhängen']['laeufe']} Läufen mit p < 0,001. "
            f"Bei einem richtigen Sampler liegt p im Mittel in 1 von 20 Läufen unter 0,05; eine Reihe von {m} Läufen hat deshalb in {dz(100 * p0, 0)} % der Fälle keinen solchen Lauf, "
            f"in {dz(100 * p1, 0)} % genau einen und in {dz(100 * (1 - p0 - p1), 0)} % mehr. Ein einzelnes p unter 0,05 beweist keinen Fehler des Samplers; das Verfahren ist erst dann verdächtig, wenn es in der ganzen Reihe auffällt.")
    return "info", text


# ====================================================================================================================== 4 Zufallsanhängen

@dataclass(frozen=True)
class AnhaengenAnalyse:
    n: int
    baeume: int                # n^(n-2)
    erreichbar: int
    sterne_erreichbar: int
    sterne_alle: int
    p_stern_anhaengen: Fraction
    p_stern_gleich: Fraction
    ziehungen: int
    sterne_gezogen: int
    alle_erreichbar: bool
    profil: tuple              # Wahrscheinlichkeit je Baum unter Anhängen (erreichbare zuerst)


def analyse_anhaengen(n, seed):
    wahr = alle_baeume(n)
    erreichbar = set(S.anhaengen_alle(n))
    stern = lambda t: max(grade(t, n)) == n - 1  # noqa: E731
    st_err = sum(1 for t in erreichbar if stern(t))
    st_alle = sum(1 for t in wahr if stern(t))
    rng = SplitMix64(S.mix_seed(C.REIHE_APP, 4, seed, n))
    gez = [S.anhaengen_baum(rng, n)[0] for _ in range(C.ANH_ZIEHUNGEN)]
    return AnhaengenAnalyse(n, len(wahr), len(erreichbar), st_err, st_alle, Fraction(st_err, factorial(n - 1)), Fraction(st_alle, len(wahr)), C.ANH_ZIEHUNGEN,
                            sum(1 for t in gez if stern(t)), all(t in erreichbar for t in gez),
                            tuple([1.0 / factorial(n - 1)] * len(erreichbar) + [0.0] * (len(wahr) - len(erreichbar))))


def verdict_anhaengen(a):
    faktor = float(a.p_stern_anhaengen / a.p_stern_gleich)
    return "info", (f"Zufallsanhängen erreicht {ganz(a.erreichbar)} von {ganz(a.baeume)} Bäumen (n = {a.n}); ein Stern kommt mit Wahrscheinlichkeit "
                    f"{a.p_stern_anhaengen.numerator}/{a.p_stern_anhaengen.denominator} vor statt {a.p_stern_gleich.numerator}/{a.p_stern_gleich.denominator} (Faktor {dz(faktor, 2)}). "
                    f"In {ganz(a.ziehungen)} Ziehungen war der Baum {ganz(a.sterne_gezogen)}-mal ein Stern ({prozent(a.sterne_gezogen / a.ziehungen)}; Formel {prozent(float(a.p_stern_anhaengen))}). "
                    f"Prüfer-Würfe treffen alle {ganz(a.baeume)} Bäume mit je 1/{ganz(a.baeume)}.")


# ====================================================================================================================== 5 Höhe

def sqrt2pin(n):
    return math.sqrt(2 * math.pi * n)


@lru_cache(maxsize=64)
def analyse_hoehe(n, seed):
    """Exakte mittlere Höhe und eine Stichprobe von HOEHE_BAEUME Prüfer-Bäumen (live, n <= 300)."""
    s = M.stichprobe("Prüfer", n, C.HOEHE_BAEUME, S.mix_seed(C.REIHE_APP, 5, seed, n))
    exakt = Z.mittlere_hoehe_exakt(n)
    m, se = M.mittel_se(s["hoehe"], s["hoehe2"], C.HOEHE_BAEUME)
    return {"n": n, "baeume": C.HOEHE_BAEUME, "exakt": exakt, "quotient_exakt": exakt / sqrt2pin(n), "mittel": m, "se": se, "z": M.z_wert(m, se, exakt)}


def verdict_hoehe(live):
    kurve = T.lade()["kurve"]
    k8, k100, k10000 = T.zeile(kurve, 8), T.zeile(kurve, 100), T.zeile(kurve, 10000)
    return "info", (f"Höhe in Kanten ab Knoten 1, gleichverteilte beschriftete Bäume, exakt gerechnet (kein Baum erzeugt): "
                    f"n = 8: {dz(k8['hoehe_exakt'], 2)} ({dz(k8['quotient'], 2)} von √(2πn)); n = 100: {dz(k100['hoehe_exakt'], 2)} ({dz(k100['quotient'], 3)}); "
                    f"n = 10.000: {dz(k10000['hoehe_exakt'], 2)} ({dz(k10000['quotient'], 3)}). Die Annäherung an das Verhältnis 1 von unten ist langsam. "
                    f"Live bei n = {live['n']}: exakt {dz(live['exakt'], 2)} ({dz(live['quotient_exakt'], 3)}), Stichprobe von {live['baeume']} Bäumen {dz(live['mittel'], 2)} "
                    f"(Standardfehler {dz(live['se'], 2)}, z = {dz(live['z'], 2)}).")


def tabelle_hoehe():
    """Zeilen der eingefrorenen Höhentabelle: exakt, Stichprobe (Mittel, Standardfehler), z, Verhältnis zu √(2πn), Blattanteil und Grad von Knoten 1 gegen exakt."""
    zeilen = []
    for r in T.lade()["hoehe"]:
        n, m = r["n"], r["baeume"]
        mh, seh = M.mittel_se(r["hoehe"], r["hoehe2"], m)
        mb, seb = M.mittel_se(r["blaetter"], r["blaetter2"], m)
        mg, seg = M.mittel_se(r["grad1"], r["grad1_2"], m)
        ex = r["exakt"]
        zeilen.append({"n": n, "baeume": m, "hoehe_exakt": ex["hoehe"], "hoehe_stichprobe": mh, "hoehe_se": seh, "z_hoehe": M.z_wert(mh, seh, ex["hoehe"]),
                       "quotient_exakt": ex["hoehe"] / sqrt2pin(n), "quotient_stichprobe": mh / sqrt2pin(n),
                       "blattanteil": mb / n, "blattanteil_exakt": ex["blaetter"] / n, "z_blaetter": M.z_wert(mb, seb, ex["blaetter"]),
                       "grad1": mg, "grad1_exakt": ex["grad1"], "z_grad1": M.z_wert(mg, seg, ex["grad1"])})
    return zeilen


# ====================================================================================================================== 6 Kosten

@lru_cache(maxsize=64)
def analyse_kosten(n, seed):
    """Live: Zufallszahlen je Baum der drei Verfahren (KOSTEN_BAEUME Bäume je Verfahren, getrennte Zufalls-Seeds) und die Kosten der drei Dekoder für einen Zufallscode."""
    zeilen = []
    formel = {"Prüfer": Z.zufallszahlen_pruefer, "Wilson": Z.zufallszahlen_wilson, "Aldous-Broder": Z.zufallszahlen_aldous_broder}
    for j, name in enumerate(("Prüfer", "Wilson", "Aldous-Broder")):
        s = M.stichprobe(name, n, C.KOSTEN_BAEUME, S.mix_seed(C.REIHE_APP, 6, seed, j, n), merkmale_zaehlen=False)
        m, se = M.mittel_se(s["wuerfe"], s["wuerfe2"], C.KOSTEN_BAEUME)
        zeilen.append({"verfahren": name, "mittel": m, "se": se, "formel": formel[name](n), "z": M.z_wert(m, se, formel[name](n))})
    code = M.zufallscodes(n, 1, S.mix_seed(C.REIHE_APP, 7, seed, n))[0]
    naiv, zeiger, heap, gleich, hz = M.dekoder_kosten(code, n)
    return {"n": n, "baeume": C.KOSTEN_BAEUME, "zeilen": tuple(tuple(z.items()) for z in zeilen), "naiv": naiv, "zeiger": zeiger, "heap": heap, "dekoder_gleich": gleich and hz}


def kosten_zeilen(live):
    return [dict(z) for z in live["zeilen"]]


def verdict_kosten(live):
    z = {r["verfahren"]: r for r in kosten_zeilen(live)}
    n = live["n"]
    return "info", (f"n = {n}, je Verfahren {live['baeume']} Bäume, Einheit Zufallszahlen je Baum (nur sie sind gezählt, nicht der Rechenaufwand): "
                    f"Prüfer {dz(z['Prüfer']['mittel'], 0)}, Wilson {dz(z['Wilson']['mittel'], 1)} (Formel {dz(z['Wilson']['formel'], 2)}), "
                    f"Aldous-Broder {dz(z['Aldous-Broder']['mittel'], 1)} (Formel {dz(z['Aldous-Broder']['formel'], 2)}). Der Prüfer-Sampler muss danach noch dekodieren: "
                    f"{live['zeiger']} Zugriffe auf das Gradfeld mit dem Zeiger (6n − 9 = {Z.zeiger_zugriffe(n)}), {ganz(live['naiv'])} mit dem naiven Decoder, "
                    f"{live['heap']} Heap-Vergleiche (drei verschiedene Einheiten, nicht gegeneinander).")


def tabelle_kosten():
    """Zeilen der eingefrorenen Kostentabelle (Zufallszahlen je Baum, Mittel, Standardfehler, Formel, z, Verhältnisse zum Prüfer-Sampler)."""
    zeilen = []
    for r in T.lade()["kosten"]:
        n, m = r["n"], r["baeume"]
        zeile = {"n": n, "baeume": m}
        for v in ("Prüfer", "Wilson", "Aldous-Broder"):
            mit, se = M.mittel_se(r[v]["wuerfe"], r[v]["wuerfe2"], m)
            zeile[v] = {"mittel": mit, "se": se, "formel": r[v]["formel"], "z": M.z_wert(mit, se, r[v]["formel"])}
        zeile["wilson_zu_pruefer"] = zeile["Wilson"]["mittel"] / zeile["Prüfer"]["mittel"]
        zeile["ab_zu_pruefer"] = zeile["Aldous-Broder"]["mittel"] / zeile["Prüfer"]["mittel"]
        zeilen.append(zeile)
    return zeilen


def tabelle_dekoder():
    zeilen = []
    for r in T.lade()["dekoder"]:
        n, m = r["n"], r["codes"]
        zeilen.append({"n": n, "codes": m, "naiv_mittel": r["naiv"] / m, "naiv_zu_n2": r["naiv"] / m / (n * n), "zeiger_min": r["zeiger_min"], "zeiger_max": r["zeiger_max"],
                       "zeiger_mittel": r["zeiger"] / m, "heap_zu_nlog": r["heap"] / m / (n * math.log2(n)),
                       "stern_naiv": r["stern"]["naiv"], "stern_zeiger": r["stern"]["zeiger"], "stern_heap_zu_nlog": r["stern"]["heap"] / (n * math.log2(n)),
                       "pfad_naiv": r["pfad"]["naiv"], "pfad_zeiger": r["pfad"]["zeiger"], "pfad_heap_zu_nlog": r["pfad"]["heap"] / (n * math.log2(n))})
    return zeilen


def verdict_dekoder():
    z = {r["n"]: r for r in tabelle_dekoder()}
    r = z[10000]
    return "info", (f"Zufallscodes, n = 10.000 ({r['codes']} Codes): naiv {dz(r['naiv_mittel'], 0)} Zugriffe auf das Gradfeld ({dz(r['naiv_zu_n2'], 3)} · n²), "
                    f"Zeiger {ganz(r['zeiger_min'])} bis {ganz(r['zeiger_max'])} (6n − 9 = {Z.zeiger_zugriffe(10000)}). Der Heap zählt in einer anderen Einheit (Vergleiche): "
                    f"{dz(r['heap_zu_nlog'], 2)} · n·log₂ n bei Zufallscodes, {dz(r['stern_heap_zu_nlog'], 2)} beim Stern-Code, {dz(r['pfad_heap_zu_nlog'], 2)} beim Pfad-Code.")

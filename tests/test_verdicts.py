"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Analysen, nicht Zufalls-Seeds. Die Tests bauen die Analysen von Hand, prüfen die Grenzen (|z| = 3 inklusive)
und jede genannte Zahl direkt."""

from fractions import Fraction

import pytest

import prc_evaluation as ev
from conftest import H1_CODE, H1_KANTEN, H1_N


def test_formatierer_deutsch():
    assert ev.dz(1234.5, 1) == "1.234,5" and ev.dz(0.734, 3) == "0,734" and ev.dz(-2.0, 2) == "-2,00"
    assert ev.ganz(16807) == "16.807" and ev.ganz(7) == "7"
    assert ev.prozent(0.0833) == "8,3 %"


def _code_analyse(hin_zurueck=True):
    return ev.CodeAnalyse(True, "", 7, H1_CODE, "eingegeben", H1_KANTEN, (), (1, 1, 3, 3, 1, 1), hin_zurueck, 43, 27, 10, 8, 90, (4, 4, 3, 3), True)


FAKTEN7 = {"n": 7, "mengen": 54264, "baeume": 16807, "codes": 16807, "decoder_verschieden": 16807, "menge_gleich": True, "hin_zurueck": 16807}


def test_verdict_code_ungueltig_ist_error_mit_der_meldung():
    kind, text = ev.verdict_code(ev.CodeAnalyse(False, "Eintrag 0 liegt nicht in 1..6", 6), None)
    assert kind == "error" and text == "Eintrag 0 liegt nicht in 1..6"


def test_verdict_code_alles_stimmt_nennt_die_zahlen():
    kind, text = ev.verdict_code(_code_analyse(), FAKTEN7)
    assert kind == "success"
    assert "54.264 Kantenmengen" in text and "16.807 Bäume (n^(n−2) = 16.807)" in text
    assert "16.807 verschiedene Bäume" in text and "in 16.807 von 16.807 Codes" in text and "Hin und zurück ja" in text


def test_verdict_code_jede_abweichung_ist_error():
    assert ev.verdict_code(_code_analyse(hin_zurueck=False), FAKTEN7)[0] == "error"
    assert ev.verdict_code(_code_analyse(), {**FAKTEN7, "menge_gleich": False})[0] == "error"
    assert ev.verdict_code(_code_analyse(), {**FAKTEN7, "decoder_verschieden": 16806})[0] == "error"
    assert ev.verdict_code(_code_analyse(), {**FAKTEN7, "hin_zurueck": 16806})[0] == "error"
    kind, text = ev.verdict_code(_code_analyse(hin_zurueck=False), FAKTEN7)
    assert "Hin und zurück NEIN" in text


def test_verdict_code_grosses_n_nennt_zufallscodes_und_bleibt_info():
    kind, text = ev.verdict_code(_code_analyse(), None, (200, 200))
    assert kind == "info" and "200 Zufallscodes" in text and "in 200 von 200" in text and "nur bis n = 8" in text
    assert ev.verdict_code(_code_analyse(), None, (199, 200))[0] == "error"


def test_verdict_falscher_decoder_nennt_12_von_16_und_100_von_125():
    k4, t4 = ev.verdict_falscher_decoder(4)
    k5, t5 = ev.verdict_falscher_decoder(5)
    assert k4 == k5 == "info"
    assert "bei n = 4 16 Bäume" in t4 and "genau die Menge der Aufzählung" in t4 and "bei 12 von 16 Codes" in t4
    assert "bei n = 5 125 Bäume" in t5 and "bei 100 von 125 Codes" in t5


def _grad(**kw):
    basis = dict(fehler="", d=(1, 1, 3, 3, 1, 1), gueltig=True, grund="", anzahl=6, aufzaehlung=6, aufzaehlung_art="Kantenmengen", ziehungen=600, verschiedene=6,
                 haeufigkeiten=(110, 105, 100, 95, 98, 92), erwartet=100.0, sd=9.13, grade_stimmen=True)
    basis.update(kw)
    return ev.GradAnalyse(**basis)


def test_verdict_grad_formel_aufzaehlung_und_ziehungen():
    kind, text = ev.verdict_grad(_grad())
    assert kind == "success"
    assert "Zu (1, 1, 3, 3, 1, 1) gibt es 6 Bäume" in text
    assert "findet 6" in text and "100,0-mal" in text and "Standardabweichung 9,1" in text and "zwischen 92 und 110" in text and "±" not in text


def test_verdict_grad_widerspruch_zur_aufzaehlung_oder_falscher_grad_ist_error():
    assert ev.verdict_grad(_grad(aufzaehlung=5))[0] == "error"
    kind, text = ev.verdict_grad(_grad(grade_stimmen=False))
    assert kind == "error" and "anderen Gradvektor" in text


def test_verdict_grad_ein_baum_kein_spielraum():
    kind, text = ev.verdict_grad(_grad(d=(1, 1, 1, 6, 1, 1, 1), anzahl=1, aufzaehlung=1, verschiedene=1, haeufigkeiten=(600,), erwartet=600.0, sd=0.0))
    assert kind == "info" and "gibt es 1 Baum (" in text and "alle 600 Ziehungen liefern denselben Baum" in text and "kein Spielraum" in text


def test_verdict_grad_ungueltig_null_baeume_und_fehler():
    kind, text = ev.verdict_grad(ev.GradAnalyse("", (2, 2, 2, 2, 2), False, "Die Summe der Grade ist 10", 0))
    assert kind == "warning" and "gibt es 0 Bäume" in text and "Summe der Grade ist 10" in text
    assert ev.verdict_grad(ev.GradAnalyse("Der Gradvektor besteht aus ganzen Zahlen"))[0] == "error"


def test_verdict_grad_viele_baeume_ohne_haeufigkeitsband():
    kind, text = ev.verdict_grad(_grad(d=(1,) * 3, anzahl=50000, aufzaehlung=None, verschiedene=600, haeufigkeiten=()))
    assert kind == "success" and "600 verschiedene Bäume" in text and "Standardabweichung" not in text


def _zb(zs):
    kz = tuple((name, 1.0, 0.1, 1.0, z) for name, z in zip(("Grad von Knoten 1", "Blätter", "Höhe"), zs))
    return ev.ZufallsAnalyse("Prüfer", 50, 400, 48.0, kz, {}, {}, {}, {})


def test_verdict_zufallsbaum_schwelle_ist_betrag_3_inklusive():
    assert ev.verdict_zufallsbaum(_zb((0.5, -2.99, 2.99)))[0] == "success"
    assert ev.verdict_zufallsbaum(_zb((0.5, 0.0, 3.0)))[0] == "warning"
    assert ev.verdict_zufallsbaum(_zb((-3.0, 0.0, 0.0)))[0] == "warning"
    kind, text = ev.verdict_zufallsbaum(_zb((0.5, -2.99, 2.99)))
    assert "400 Bäume" in text and "48,0 Zufallszahlen" in text and "Blätter z = -2,99" in text and "|z| = 3" in text and "beweist die Gleichverteilung nicht" in text


def _chi(p_pro_verfahren):
    laeufe = {v: [{"seed_nr": i, "chi2": 0.0, "p": p} for i, p in enumerate(ps)] for v, ps in p_pro_verfahren.items()}
    return {"n": 5, "ziehungen": 125000, "seeds": 20, "laeufe": laeufe}


def test_chi_zusammenfassung_und_verdict_chi_zahlen():
    ps = [0.5] * 19 + [0.018]
    tab = _chi({"Prüfer": ps, "Wilson": [0.3] * 20, "Aldous-Broder": [0.9] * 20, "Zufallsanhängen": [0.0] * 20})
    z = ev.chi_zusammenfassung(tab)
    assert z["Prüfer"]["unter_005"] == 1 and z["Prüfer"]["kleinstes"] == 0.018 and z["Prüfer"]["median"] == 0.5
    assert z["Zufallsanhängen"]["unter_0001"] == 20
    kind, text = ev.verdict_chi(tab)
    assert kind == "info"
    assert "Prüfer: 1 von 20 (kleinstes p = 0,018)" in text and "Wilson: 0 von 20" in text and "Zufallsanhängen: 20 von 20 Läufen mit p < 0,001" in text
    assert "in 36 % der Fälle keinen solchen Lauf" in text and "in 38 % genau einen" in text and "in 26 % mehr" in text


def test_binomial_20_5_prozent():
    assert ev.binomial_wahrscheinlichkeit(0) == pytest.approx(0.95 ** 20) == pytest.approx(0.3585, abs=1e-4)
    assert ev.binomial_wahrscheinlichkeit(1) == pytest.approx(20 * 0.05 * 0.95 ** 19) == pytest.approx(0.3774, abs=1e-4)


def test_verdict_anhaengen_n5_von_hand():
    a = ev.AnhaengenAnalyse(5, 125, 24, 2, 5, Fraction(2, 24), Fraction(5, 125), 20000, 1700, True, ())
    kind, text = ev.verdict_anhaengen(a)
    assert kind == "info"
    assert "24 von 125 Bäumen" in text and "1/12 vor statt 1/25" in text and "Faktor 2,08" in text
    assert "1.700-mal ein Stern (8,5 %; Formel 8,3 %)" in text and "je 1/125" in text


def test_verdict_kosten_nennt_formel_und_einheiten():
    zeilen = tuple(tuple(z.items()) for z in (
        {"verfahren": "Prüfer", "mittel": 38.0, "se": 0.0, "formel": 38.0, "z": 0.0},
        {"verfahren": "Wilson", "mittel": 78.0, "se": 1.0, "formel": 76.05, "z": 1.95},
        {"verfahren": "Aldous-Broder", "mittel": 167.9, "se": 3.0, "formel": 165.9, "z": 0.67}))
    live = {"n": 40, "baeume": 300, "zeilen": zeilen, "naiv": 1234, "zeiger": 231, "heap": 400, "dekoder_gleich": True}
    kind, text = ev.verdict_kosten(live)
    assert kind == "info"
    assert "Prüfer 38," in text and "Wilson 78,0 (Formel 76,05)" in text and "Aldous-Broder 167,9 (Formel 165,90)" in text
    assert "231 Zugriffe auf das Gradfeld mit dem Zeiger (6n − 9 = 231)" in text and "1.234 mit dem naiven" in text and "400 Heap-Vergleiche" in text
    assert "nur sie sind gezählt, nicht der Rechenaufwand" in text


def test_hoehe_hilfsgroessen():
    assert ev.sqrt2pin(2) == pytest.approx((4 * 3.141592653589793) ** 0.5)


def test_verschiedene_anordnungen_zaehlt_multimengen_richtig():
    assert len(list(ev.verschiedene_anordnungen([1, 1, 2, 2]))) == 6 and len(list(ev.verschiedene_anordnungen([1, 2, 3]))) == 6
    assert list(ev.verschiedene_anordnungen([])) == [()] and list(ev.verschiedene_anordnungen([4, 4])) == [(4, 4)]


def test_parse_grad_meldungen():
    assert ev.parse_grad("1, 1;3 3,1,1")[0] == (1, 1, 3, 3, 1, 1)
    assert "ganzen Zahlen" in ev.parse_grad("1,a,3")[1] and "mindestens 2" in ev.parse_grad("1")[1] and "Höchstens 12" in ev.parse_grad(",".join(["1"] * 13))[1]

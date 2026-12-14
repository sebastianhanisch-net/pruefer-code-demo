"""Jede Zahl aus README, App-Text und Preset-Hilfen, nachgerechnet (DEMO-PLAYBOOK §4): aus der eingefrorenen Datei, den Zählformeln und den Auswertungsfunktionen der App.

Zähleinheiten: Codes (Aufzählung, Dekoder), Bäume je Tabellenzeile (Höhe, Kosten), Läufe (Chi-Quadrat), Zufallszahlen je Baum, Zugriffe je Dekoder-Lauf."""

import math
import re
from pathlib import Path

import pytest

import prc_codec as K
import prc_constants as C
import prc_evaluation as ev
import prc_tabellen as T
import prc_zaehlen as Z
from prc_baum import beschriftete_je_form
from conftest import H1_CODE, H1_N

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
APP = (ROOT / "app.py").read_text(encoding="utf-8")
TAB = T.lade()


def _zeile(liste, n):
    return T.zeile(liste, n)


# ---------------------------------------------------------------------------------------------------------------------- Aufzählung und Zuordnung

def test_aufzaehlung_n_2_bis_8_und_readme_zahlen():
    for r in TAB["enumeration"]:
        n = r["n"]
        assert r["menge_gleich"] and r["baeume"] == r["decoder_verschieden"] == r["codes"] == r["hin_zurueck"] == Z.cayley(n)
        assert r["zeiger_min"] == r["zeiger_max"] == 6 * n - 9
    n8 = _zeile(TAB["enumeration"], 8)
    assert n8["mengen"] == 1184040 == math.comb(28, 7) and n8["baeume"] == 262144
    assert "n = 8: 1.184.040 Kantenmengen mit 7 Kanten, 262.144 davon Bäume" in README
    assert "Für n = 2 bis 8" in README


def test_falscher_decoder_zahlen():
    assert ev.falscher_decoder_befund(4) == (16, True, 12, 16)
    assert ev.falscher_decoder_befund(5) == (125, True, 100, 125)
    assert "bei n = 4 alle 16 und bei n = 5 alle 125 Bäume" in README and "12 von 16 beziehungsweise 100 von 125" in README


def test_handbeispiel_zahlen():
    a = ev.analyse_code(H1_N, "3,3,4,4", 391)
    assert a.code == H1_CODE and a.grade == (1, 1, 3, 3, 1, 1) and a.naiv == 43 and a.zeiger == 27 == 6 * H1_N - 9 and a.codes_form == 90 and a.aut == 8
    assert Z.anzahl_baeume_gradvektor([1, 1, 3, 3, 1, 1]) == 6
    for text in ("Code (3, 3, 4, 4)", "Grade (1, 1, 3, 3, 1, 1)", "6 Bäume zu diesen Graden", "90 Codes in der Form des Baums (Zahl der Automorphismen 8)", "Naiv 43, Zeiger 27 Zugriffe"):
        assert text in README, text


def test_stern_und_formen_bei_n_5():
    assert beschriftete_je_form(5) == [5, 60, 60]
    assert "Stern bei n = 5: 5 Codes, jede der beiden anderen Formen 60" in README
    assert "bei n = 5 hat der Stern 5, jede der beiden anderen Formen 60" in APP


# ---------------------------------------------------------------------------------------------------------------------- Dekoder

def test_dekoder_tabelle_und_readme_zahlen():
    zeilen = {r["n"]: r for r in ev.tabelle_dekoder()}
    for n, r in zeilen.items():
        assert r["zeiger_min"] == r["zeiger_max"] == r["stern_zeiger"] == r["pfad_zeiger"] == 6 * n - 9
        assert 2 * r["stern_naiv"] == n * n + 11 * n - 18 and r["stern_naiv"] == r["pfad_naiv"]
    assert [zeilen[n]["codes"] for n in (10, 30, 100, 300, 1000, 3000, 10000)] == [30, 30, 30, 30, 30, 15, 10]
    assert ev.dz(zeilen[10000]["naiv_zu_n2"], 3) == "0,501" and "0,501·n² bei n = 10.000" in README
    assert "n²/2 + 5,5n − 9" in README and "Zufallscodes (30 je n bis 1000, 15 bei 3000, 10 bei 10.000)" in README


# ---------------------------------------------------------------------------------------------------------------------- Kosten

def test_kosten_verhaeltnisse_und_z_werte():
    zeilen = ev.tabelle_kosten()
    assert [r["n"] for r in zeilen] == [8, 40, 100, 300, 1000]
    assert min(r["baeume"] for r in zeilen) == 1000 and max(r["baeume"] for r in zeilen) == 20000
    w = [r["wilson_zu_pruefer"] for r in zeilen]
    a = [r["ab_zu_pruefer"] for r in zeilen]
    assert (ev.dz(min(w), 2), ev.dz(max(w), 2)) == ("1,97", "2,04")
    assert (ev.dz(min(a), 1), ev.dz(max(a), 1)) == ("3,0", "7,5")
    assert all(abs(r[v]["z"]) < C.Z_SCHWELLE for r in zeilen for v in ("Prüfer", "Wilson", "Aldous-Broder")) and len(zeilen) * 3 == 15
    assert all(r["Prüfer"]["mittel"] == r["n"] - 2 and r["Prüfer"]["se"] == 0 for r in zeilen)
    for text in ("gemessen 1,97 bis 2,04 mit Stichprobenrauschen", "bei n = 8 das 3,0-Fache, bei n = 1000 das 7,5-Fache", "gemessen 1,97- bis 2,04-fach, Formel 2,00- bis 2,04-fach", "bei n = 8 3,0-fach, bei n = 1000 7,5-fach", "alle 15 Mittel weichen um weniger als 3 Standardfehler von den Formeln ab", "1.000 bis 20.000 Bäume"):
        assert text in README, text


# ---------------------------------------------------------------------------------------------------------------------- Chi-Quadrat

def test_chi_quadrat_zahlen():
    z = ev.chi_zusammenfassung()
    assert TAB["chi"]["n"] == 5 and TAB["chi"]["ziehungen"] == 125000 and Z.cayley(5) == 125
    assert [z[v]["laeufe"] for v in z] == [20, 20, 20, 20]
    assert (z["Prüfer"]["unter_005"], z["Wilson"]["unter_005"], z["Aldous-Broder"]["unter_005"], z["Zufallsanhängen"]["unter_005"]) == (0, 0, 2, 20)
    assert z["Zufallsanhängen"]["unter_0001"] == 20 and ev.dz(z["Aldous-Broder"]["kleinstes"], 3) == "0,009"
    assert ev.dz(ev.binomial_wahrscheinlichkeit(0) + ev.binomial_wahrscheinlichkeit(1), 2) == "0,74"      # 26 % der Reihen haben mehr als einen Lauf unter 0,05
    for text in ("Prüfer 0, Wilson 0, Aldous–Broder 2 (kleinstes p = 0,009), Zufallsanhängen 20 (alle p < 0,001)", "etwa 26 % der Reihen"):
        assert text in README, text


# ---------------------------------------------------------------------------------------------------------------------- Höhe

def test_hoehe_zahlen():
    kurve = {r["n"]: r for r in TAB["kurve"]}
    assert [ev.dz(kurve[n]["hoehe_exakt"], 2) for n in (8, 100, 1000, 10000)] == ["4,26", "21,80", "75,61", "246,62"]
    assert [ev.dz(kurve[n]["quotient"], 3) for n in (8, 100, 1000, 10000)] == ["0,600", "0,870", "0,954", "0,984"]
    zeilen = ev.tabelle_hoehe()
    assert all(abs(r[k]) < C.Z_SCHWELLE for r in zeilen for k in ("z_hoehe", "z_blaetter", "z_grad1")) and len(zeilen) == 7
    assert min(r["baeume"] for r in zeilen) == 1500 and max(r["baeume"] for r in zeilen) == 20000
    for text in ("n = 8 4,26; n = 100 21,80; n = 1000 75,61; n = 10.000 246,62", "0,60; 0,870; 0,954; 0,984", "(1.500 bis 20.000 Bäume je Zeile)"):
        assert text in README, text
    assert "bei n = 8 ist das Verhältnis zu √(2πn) 0,60, bei n = 100 0,87" in APP.replace("Bei n = 8", "bei n = 8")


# ---------------------------------------------------------------------------------------------------------------------- Zufallsanhängen

def test_zufallsanhaengen_n5_und_n50():
    a = ev.analyse_anhaengen(5, C.DEFAULT_SEED)
    assert (a.erreichbar, a.baeume) == (24, 125) and str(a.p_stern_anhaengen) == "1/12" and str(a.p_stern_gleich) == "1/25"
    zb = ev.analyse_zufallsbaum("Zufallsanhängen", 50, 400, C.DEFAULT_SEED)
    assert all(abs(z) > 30 for *_, z in zb.kennzahlen)
    z_nach_name = {name: z for name, _, _, _, z in zb.kennzahlen}
    assert round(abs(z_nach_name["Grad von Knoten 1"])) == 30 and abs(z_nach_name["Höhe"]) > 100      # „rund 30“ beim Grad, „über 100“ bei der Höhe (README, Zufalls-Seed der Voreinstellung)
    assert "24 von 125 Bäumen; ein Stern kommt mit Wahrscheinlichkeit 1/12 vor statt 1/25" in README
    assert "um rund 30 (Grad von Knoten 1) bis über 100 Standardfehler (Höhe) ab" in README


# ---------------------------------------------------------------------------------------------------------------------- Gradvektoren und Presets

def test_gradvektor_zahlen_der_presets():
    assert Z.anzahl_baeume_gradvektor([1, 1, 1, 6, 1, 1, 1]) == 1
    assert Z.anzahl_baeume_gradvektor([1, 2, 2, 2, 2, 2, 1]) == 120 == 5 * 4 * 3 * 2
    assert Z.cayley(7) == 16807 and "16.807" in C.PRESET_HELP["Alle Bäume bei n = 7"]
    h = C.PRESET_HELP
    assert "5! = 120 Bäume" in h["Gradvektor Pfad (120 Bäume)"] and "Grad 6" in h["Gradvektor Stern (ein Baum, kein Spielraum)"]
    assert "50 Knoten, 400 Bäume" in h["Aldous-Broder statt Prüfer (kein Unterschied)"] and "50 Knoten, 400 Bäume" in h["Zufallsanhängen statt Prüfer (Falle)"]
    assert (C.PRESETS["Aldous-Broder statt Prüfer (kein Unterschied)"]["n_zb"], C.PRESETS["Aldous-Broder statt Prüfer (kein Unterschied)"]["baeume_zb"]) == (50, 400)
    assert "n = 300" in h["Höhe bei n = 300"] and "200 gezogenen" in h["Höhe bei n = 300"] and C.HOEHE_BAEUME == 200
    assert "n = 10 bis 10.000" in h["Höhe bei n = 300"] and [r["n"] for r in TAB["hoehe"]][0] == 10 and [r["n"] for r in TAB["hoehe"]][-1] == 10000
    k = h["Kosten bei n = 8"]
    assert "Prüfer 6, Wilson 12,25, Aldous-Broder 18,15" in k
    assert (Z.zufallszahlen_pruefer(8), Z.zufallszahlen_wilson(8), round(Z.zufallszahlen_aldous_broder(8), 2)) == (6, 12.25, 18.15)
    assert "(3, 3, 4, 4)" in h["Handbeispiel n = 6"] and "(1, 1, 3, 3, 1, 1)" in h["Handbeispiel n = 6"]


def test_gradvektor_formel_summe_und_anzahl_der_vektoren():
    assert [Z.anzahl_gradvektoren(n) for n in (3, 4, 5, 6)] == [3, 10, 35, 126]
    assert Z.anzahl_gradvektoren(6) == 126                      # C(2n−3, n−1) mit n = 6: C(9, 5)


def test_app_zaehlt_20_laeufe_je_verfahren_und_die_grenzen_tabelle():
    assert TAB["chi"]["seeds"] == 20 and C.GRAD_ZIEHUNGEN == 600 and C.ANH_ZIEHUNGEN == 20000 and C.KOSTEN_BAEUME == 300
    assert "20 Läufe je Verfahren" in APP and "125.000 Ziehungen" in APP
    assert f"{C.GRAD_ZIEHUNGEN} Ziehungen" in APP or "GRAD_ZIEHUNGEN" in APP


def test_readme_zahl_der_tests_stimmt_mit_der_sammlung():
    m = re.search(r"\*\*(\d+) Tests\*\*", README)
    if m is None:
        pytest.skip("keine Testzahl im README")
    import subprocess
    import sys
    res = subprocess.run([sys.executable, "-B", "-m", "pytest", "tests", "--collect-only", "-q", "-p", "no:cacheprovider"], capture_output=True, text=True, encoding="utf-8",
                         cwd=ROOT, timeout=170, stdin=subprocess.DEVNULL)
    zahl = int(re.search(r"(\d+) tests? collected", res.stdout).group(1))
    assert int(m.group(1)) == zahl


def test_codec_zugriffszahl_im_readme_ist_die_gemessene():
    assert K.decode_zeiger(H1_CODE, H1_N)[1] == 27 and K.decode_naiv(H1_CODE, H1_N)[1] == 43

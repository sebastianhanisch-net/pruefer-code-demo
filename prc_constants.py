"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Zufalls-Seeds: die App rechnet mit `REIHE_APP` und dem Zufalls-Seed des Nutzers (`mix_seed`, je Abschnitt eigener Teil), die eingefrorenen Tabellen mit
`REIHE_TABELLEN` (`tools/prc_make_tables.py`); beide Reihen sind getrennt, nichts wird auf den Zufalls-Seeds abgestimmt, die später bewertet werden."""

N_MIN, N_MAX, DEFAULT_N = 3, 12, 6                 # Abschnitt 1: Knoten des Baums (Aufzählung aller Bäume bis n = 7, n = 8 eingefroren)
ENUM_MAX_LIVE = 7                                  # bis hierher wird in der App aufgezählt (n = 7: 54.264 Kantenmengen)
SEED_MAX, DEFAULT_SEED = 999999, 391
DEFAULT_CODE = "3,3,4,4"                           # Handbeispiel H1; leer = Zufallscode aus dem Zufalls-Seed
DEFAULT_GRAD = "1,1,3,3,1,1"                       # Gradvektor des Handbeispiels
GRAD_N_MAX = 12                                    # Abschnitt 2: höchstens 12 Knoten
GRAD_ZIEHUNGEN = 600
GRAD_ENUM_MAX = 5040                               # Aufzählung über die Codes nur bis so viele Bäume (n <= 7: unabhängige Aufzählung)

GENERATOREN = ("Prüfer", "Aldous-Broder", "Wilson", "Zufallsanhängen")
DEFAULT_GENERATOR = "Prüfer"
N_ZB_MIN, N_ZB_MAX, DEFAULT_N_ZB = 5, 200, 50      # Abschnitt 3
BAEUME_MIN, BAEUME_MAX, DEFAULT_BAEUME = 100, 1000, 400
Z_SCHWELLE = 3.0                                   # |z| >= 3 gilt als Abweichung (vor dem Lauf festgelegt; drei Werte: Fehlalarm in etwa 0,8 % der Läufe)

N_ANH_MIN, N_ANH_MAX, DEFAULT_N_ANH = 4, 7, 5      # Abschnitt 4
ANH_ZIEHUNGEN = 20000

N_HOEHE_MIN, N_HOEHE_MAX, DEFAULT_N_HOEHE = 3, 300, 100   # Abschnitt 5
HOEHE_BAEUME = 200

N_KOSTEN_MIN, N_KOSTEN_MAX, DEFAULT_N_KOSTEN = 5, 40, 40  # Abschnitt 6
KOSTEN_BAEUME = 300

REIHE_APP = 100391                                 # Messreihe der App (mix_seed-Teil 0)
REIHE_TABELLEN = 200391                            # Messreihe der eingefrorenen Tabellen (getrennt von der App)

COLOR_MAIN = "#2F6B65"
COLOR_OTHER = "rgba(150,150,150,0.55)"
COLOR_LINE = "#4c78a8"
COLOR_ACCENT = "#d95f02"
COLOR_BAD = "#b03a2e"

PRESETS = {
    "Handbeispiel n = 6": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Alle Bäume bei n = 7": {
        "n": 7, "code": "", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Ungültiger Code (Gegenfall)": {
        "n": 6, "code": "0,1,2,3", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Gradvektor Stern (ein Baum, kein Spielraum)": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,1,6,1,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Gradvektor Pfad (120 Bäume)": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,2,2,2,2,2,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Aldous-Broder statt Prüfer (kein Unterschied)": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Aldous-Broder", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Zufallsanhängen statt Prüfer (Falle)": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Zufallsanhängen", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 40,
    },
    "Höhe bei n = 300": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 300, "n_kosten": 40,
    },
    "Kosten bei n = 8": {
        "n": 6, "code": "3,3,4,4", "seed": DEFAULT_SEED, "grad": "1,1,3,3,1,1", "generator": "Prüfer", "n_zb": 50, "baeume_zb": 400,
        "n_anh": 5, "n_hoehe": 100, "n_kosten": 8,
    },
}
PRESET_HELP = {
    "Handbeispiel n = 6": "Der Baum mit den Kanten 1–3, 2–3, 3–4, 4–5, 4–6 hat den Code (3, 3, 4, 4); Gradvektor (1, 1, 3, 3, 1, 1); alle übrigen Abschnitte in der Voreinstellung.",
    "Alle Bäume bei n = 7": "Zufallscode für n = 7: die App zählt alle 16.807 Bäume aus allen Kantenmengen und prüft, dass der Decoder genau diese liefert.",
    "Ungültiger Code (Gegenfall)": "Code (0, 1, 2, 3) für n = 6: ein Eintrag 0 liegt nicht in 1..6, die App meldet den Fehler statt einen Baum zu zeichnen.",
    "Gradvektor Stern (ein Baum, kein Spielraum)": "Gradvektor (1, 1, 1, 6, 1, 1, 1): ein Knoten hat Grad 6, alle anderen Grad 1. Es gibt genau einen Baum, das Mischen ändert nichts.",
    "Gradvektor Pfad (120 Bäume)": "Gradvektor (1, 2, 2, 2, 2, 2, 1) für n = 7: Knoten 1 und 7 sind Enden, 5! = 120 Bäume (Wege durch die fünf übrigen Knoten).",
    "Aldous-Broder statt Prüfer (kein Unterschied)": "50 Knoten, 400 Bäume mit Aldous-Broder: Grad, Blattzahl und Höhe weichen nicht von den exakten Werten gleichverteilter Bäume ab.",
    "Zufallsanhängen statt Prüfer (Falle)": "50 Knoten, 400 Bäume, bei denen jeder neue Knoten an einen zufälligen früheren hängt: Höhe und Grad von Knoten 1 weichen stark ab, der Baum ist nicht gleichverteilt.",
    "Höhe bei n = 300": "Mittlere Höhe gleichverteilter Bäume bei n = 300, exakt gerechnet und aus 200 gezogenen Bäumen, gegen √(2πn); die eingefrorene Tabelle zeigt n = 10 bis 10.000.",
    "Kosten bei n = 8": "n = 8: Zufallszahlen je Baum im Mittel, Prüfer 6, Wilson 12,25, Aldous-Broder 18,15 (Formeln); gezählt sind nur Zufallszahlen, nicht das Dekodieren.",
}

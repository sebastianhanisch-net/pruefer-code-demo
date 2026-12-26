# Prüfer-Code: Bäume kodieren, zählen und gleichverteilt würfeln – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-pruefer-code-demo.streamlit.app/)**

Interaktive Konzept-Demo zum **Prüfer-Code** (englisch Prüfer sequence), das erste Stück der Linie „Bäume zählen“ von [Sebastian Hanisch](https://sebastianhanisch.net). Das Repository gehört zu `github.com/sebastianhanisch-net/pruefer-code-demo`. Die Demo kodiert und dekodiert Bäume auf n beschrifteten Knoten, prüft die Zuordnung gegen die Aufzählung aller Bäume, zählt Bäume zu einem vorgegebenen Gradvektor, würfelt gleichverteilte Zufallsbäume und vergleicht, was das Würfeln an Zufallszahlen kostet. Alle Daten sind erfunden; die Demo gibt keine Beratung. Anwendungsbeispiel: n erfundene Standorte sollen mit n−1 Leitungen so verbunden werden, dass jeder jeden erreicht, und man will ein solches Netz gleichverteilt zufällig ziehen.

## Kernfrage und Kernbotschaft

**Wie zieht man einen gleichverteilten Zufallsbaum auf n beschrifteten Knoten, und was kostet das?** Antwort in einem Absatz (gemessen, Zählweise: beschriftete Bäume auf dem vollständigen Graphen):

Ein Prüfer-Würfel zieht n−2 Zufallszahlen und dekodiert sie mit 6n−9 Zugriffen auf ein Gradfeld; Wilson braucht im Mittel 2(n−1)²/n Zufallszahlen, also rund doppelt so viele (Formel 2,00- bis 2,04-fach für n = 8 bis 1000; gemessen 1,97 bis 2,04 mit Stichprobenrauschen), Aldous–Broder (n−1)·H(n−1): bei n = 8 das 3,0-Fache, bei n = 1000 das 7,5-Fache, mit n wachsend. Gezählt sind nur Zufallszahlen und Zugriffe, keine Zeit.

Was die Aussage **nicht** sagt: nichts über Netze, in denen Kanten fehlen (dort ist der Prüfer-Würfel nicht anwendbar), nichts über Wanduhrzeiten, nichts über Speicher.

## Modell

* **Baum:** zusammenhängend, n−1 Kanten, kreisfrei, Knoten 1..n **beschriftet** (zwei Bäume sind verschieden, wenn ihre Kantenmengen verschieden sind). Zählweise überall beschriftet; „Formen“ (Bäume bis auf Umbenennung) werden nur im Abschnitt zu Automorphismen gezählt.
* **Prüfer-Code:** n−2 mal das kleinste Blatt entfernen und seinen Nachbarn aufschreiben (Code der Länge n−2 über 1..n); Umkehrung: Schritt i verbindet den kleinsten Knoten, der weder entfernt wurde noch im Rest des Codes steht, mit dem i-ten Eintrag. Der Grad eines Knotens ist 1 plus seine Häufigkeit im Code. Daraus: n^(n−2) Bäume, (n−2)!/∏(dᵢ−1)! Bäume zu einem Gradvektor, C(2n−3, n−1) Gradvektoren, Blattzahl-Verteilung über Stirling-Zahlen, Grad eines festen Knotens 1 + Binomial(n−2, 1/n).
* **Vier Dekoder** (alle liefern denselben Baum, Test): nach der Definition (Mengen), „naiv“ (kleinstes Blatt jedes Mal von vorn gesucht, Einheit Zugriffe auf das Gradfeld), mit Zeiger (eigene Umsetzung mit einem Zeiger, der nur aufwärts läuft; dass sich in linearer Zeit dekodieren lässt, ist bekannt, siehe Paulden und Smith 2007; gleiche Einheit wie naiv) und mit Heap (Einheit Vergleiche, nicht gegen die Zugriffe aufrechenbar).
* **Sampler auf K_n:** Prüfer (n−2 Zufallszahlen), Aldous–Broder (Irrfahrt bis alle Knoten besucht sind, Start Knoten 1), Wilson (schleifenlöschende Irrfahrten, feste Wurzel 1) und als Falle **Zufallsanhängen** (Knoten i hängt sich an einen gleichverteilt gewählten früheren Knoten; nicht gleichverteilt). Zähleinheit der Kosten: ein Aufruf des Zufallsgenerators.
* Die Formeln stehen vollständig im 📐-Expander der App.

## Methodik

Zufall: ein exakt festgelegter SplitMix64 (`prc_rng.py`, Kopie der Vorlage, per Hash geprüft); jeder Zufalls-Seed einer Messung entsteht aus Messreihe, Abschnitt, Zufalls-Seed und Größe (`mix_seed`), die Messreihe der App und die der eingefrorenen Tabellen sind getrennt. Die exakte mittlere Höhe eines gleichverteilten Baums ab Knoten 1 kommt aus der erzeugenden Funktion R_h(x) = x·exp(R_(h−1)(x)) und braucht keinen erzeugten Baum. Stichproben werden als ganzzahlige Summen und Summen der Quadrate gehalten (Mittel und Standardfehler daraus), Abweichungen vom Exakten gelten ab |z| ≥ 3 (vor den Läufen festgelegt). Teure Raster liegen eingefroren in `prc_eingefroren.json` (Erzeuger `tools/prc_make_tables.py`, `--check` rechnet die kleinen Zellen neu); live gerechnet wird, was in wenigen Sekunden fertig ist (Aufzählung bis n = 7).

## Befunde (gemessen, keine Behauptungen)

Die Zahlen sind gemessen oder exakt gerechnet; `tests/test_claims.py` rechnet die meisten davon nach (Aufzählung, eingefrorene Tabellen, Zählformeln) und prüft, dass sie wörtlich hier stehen. Nicht jeder Satz ist so belegt: Aussagen wie „kein Beweis für alle n“ oder die Einordnung von 2 Läufen unter 0,05 sind Einordnung, keine geprüfte Zahl. Zähleinheit je Befund in der Zeile.

| Frage | Befund (Voraussetzung) |
|---|---|
| Stimmt die Zuordnung Code ↔ Baum? | Für n = 2 bis 8 liefert der Zeiger-Dekoder aus allen n^(n−2) Codes genau die Menge der aufgezählten Bäume (n = 8: 1.184.040 Kantenmengen mit 7 Kanten, 262.144 davon Bäume), und Kodieren der Dekodierung gibt jeden Code zurück (Zähleinheit: Codes). |
| Warum zwei Prüfungen? | Ein absichtlich falscher Decoder (größtes statt kleinstes Blatt) liefert bei n = 4 alle 16 und bei n = 5 alle 125 Bäume, die Mengenprüfung sieht den Fehler also nicht; Hin und zurück scheitert bei 12 von 16 beziehungsweise 100 von 125 Codes. |
| Handbeispiel | n = 6, Kanten 1–3, 2–3, 3–4, 4–5, 4–6: Code (3, 3, 4, 4), Grade (1, 1, 3, 3, 1, 1), 6 Bäume zu diesen Graden, 90 Codes in der Form des Baums (Zahl der Automorphismen 8). Naiv 43, Zeiger 27 Zugriffe. |
| Wie teuer ist der Dekoder? | Zeiger: genau 6n−9 Zugriffe in allen geprüften Fällen (alle Codes bis n = 8, Zufallscodes (30 je n bis 1000, 15 bei 3000, 10 bei 10.000), Stern- und Pfad-Code bis n = 10.000); kein Beweis für alle n. Naiv beim Stern-Code n²/2 + 5,5n − 9, bei Zufallscodes 0,501·n² bei n = 10.000. |
| Was kostet das Würfeln? | Zufallszahlen je Baum, Mittel über 1.000 bis 20.000 Bäume je Zeile: Prüfer n−2, Wilson rund das Doppelte (gemessen 1,97- bis 2,04-fach, Formel 2,00- bis 2,04-fach; die 1,97 ist Stichprobenrauschen), Aldous–Broder bei n = 8 3,0-fach, bei n = 1000 7,5-fach, mit n wachsend; alle 15 Mittel weichen um weniger als 3 Standardfehler von den Formeln ab. |
| Sind die Sampler gleichverteilt? | Chi-Quadrat-Test bei n = 5 (125 Bäume, 125.000 Ziehungen), 20 vorab festgelegte Zufalls-Seeds je Verfahren: Läufe mit p < 0,05: Prüfer 0, Wilson 0, Aldous–Broder 2 (kleinstes p = 0,009), Zufallsanhängen 20 (alle p < 0,001). Bei einem richtigen Sampler sind im Mittel 1 von 20 Läufen unter 0,05; zwei bei Aldous–Broder sind kein Beleg gegen das Verfahren (das Verfahren ist gleichverteilt, Satz). |
| Zufallsanhängen | Erreicht bei n = 5 nur 24 von 125 Bäumen; ein Stern kommt mit Wahrscheinlichkeit 1/12 vor statt 1/25. Bei n = 50, 400 Bäumen (Zufalls-Seed der Voreinstellung): Höhe, Blattzahl und Grad von Knoten 1 weichen um rund 30 (Grad von Knoten 1) bis über 100 Standardfehler (Höhe) ab, jeweils als Abstand des Stichprobenmittels vom exakten Erwartungswert in Standardfehlern des Mittels; die 30 beim Grad hängt am Zufalls-Seed. |
| Wie wächst die Höhe? | Mittlere Höhe in Kanten ab Knoten 1, exakt: n = 8 4,26; n = 100 21,80; n = 1000 75,61; n = 10.000 246,62; Verhältnis zu √(2πn) 0,60; 0,870; 0,954; 0,984. Die Stichproben der Tabelle (1.500 bis 20.000 Bäume je Zeile) weichen alle um weniger als 3 Standardfehler ab. |

## Befunde und Korrekturen gegenüber dem Plan

* Die Chi-Quadrat-Reihe wurde nach dem Gegenlesen mit einer **vorab festgelegten** Reihe von 20 Zufalls-Seeds neu gemessen (Messreihe 200391); das einzelne p = 0,018 des Plans taucht nicht mehr auf. Neu ist die Beobachtung bei Aldous–Broder (2 von 20), die der Plan nicht kannte; sie liegt im Bereich dessen, was bei 20 Läufen eines richtigen Samplers vorkommt (etwa 26 % der Reihen haben mehr als einen Lauf unter 0,05).
* Die Höhe wird exakt vorgerechnet und neben die Stichprobe gestellt (Gegenlesen B-A1-2); „100 ± 9“ steht als Standardabweichung 9,1.
* Der Heap zählt Vergleiche, der Zeiger und der naive Decoder Zugriffe: nie in derselben Spalte.

## Ehrliche Grenzen

* Gleichverteilt über **beschriftete** Bäume; bei Bäumen mit Symmetrien gehören weniger Codes zu einer Form (Stern bei n = 5: 5 Codes, jede der beiden anderen Formen 60).
* Der Prüfer-Würfel zieht Bäume auf dem **vollständigen** Graphen. Wo Kanten fehlen, ist er nicht anwendbar.
* „6n−9 Zugriffe für jeden Code“ ist für alle Codes bis n = 8 geprüft und für Zufalls-, Stern- und Pfad-Codes bis n = 10.000; ein Beweis steht nicht in der Demo.
* Die Formeln für die Zufallszahlen von Wilson und Aldous–Broder sind für n = 3 bis 6 an exakten Zustandsketten geprüft. Die für Aldous–Broder folgt darüber hinaus für alle n aus den Wartezeiten auf den nächsten neuen Knoten; die für Wilson ist darüber nur gegen Messungen gehalten.
* Gezählt werden Zufallszahlen und Zugriffe, nie Zeit; auf Streamlit Cloud wurde die Laufzeit nicht gemessen.
* Literatur: Paulden und Smith 2007 (Electronic Journal of Combinatorics 14, R55) nennen Cayley 1889 für n^(n−2) und Prüfer 1918 für den Code und untersuchen ein Dekodierverfahren nach Cho u. a., das den Code von rechts nach links liest; Rényi und Szekeres 1967 (On the height of trees) zeigen, dass die mittlere Höhe wie √(2πn) wächst. „Im Portfolio kein Treffer“ ist keine Neuheitsaussage.

## Verifikation

Die Suite hat **178 Tests**.

- **Kern:** Handbeispiel H1 von Hand gerechnet (`tests/conftest.py`), alle vier Dekoder gleich für alle Codes bis n = 7, Hin und zurück, Zugriffszählung, Randfälle (n = 1, 2, 3, ungültige Codes), absichtlich falsche Decoder werden gefunden.
- **Orakel:** `tests/test_oracle_pruefer_code.py`: eigener Kodierer und Dekoder im Test, networkx (`from_prufer_sequence`, `to_prufer_sequence`, `nonisomorphic_trees`, Isomorphie-Zählung; importorskip), Aufzählung mit Union-Find.
- **Zählformeln** gegen Aufzählung (Gradvektoren, Blattzahl, Grad von Knoten 1, exakte Höhe n = 3 bis 8), Chi-Quadrat-p-Wert gegen `scipy.stats.chi2.sf`, Kostenformeln gegen exakte Zustandsketten.
- **Verdikte** an von Hand gesetzten Werten (`tests/test_verdicts.py`), **Presets** (jedes zeigt, was sein Name sagt), **Layout** (Schnellstart oben, aktives Preset hervorgehoben), **AppTest** (jeder Button, jeder Regler am Rand, Textfelder mit Unsinn), Footer, Laufzeit-Importe, Zufallsquelle per Hash, Tabellenerzeuger `--check`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `prc_baum.py` | Bäume: Aufzählung, Grade, Höhe, Formen und Automorphismen, Zeichnung |
| `prc_codec.py` | Kodieren und die vier Dekoder, Schritt-Tabelle, absichtlich falscher Decoder |
| `prc_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets |
| `prc_evaluation.py` | Kennzahlen je Abschnitt und die Verdikte |
| `prc_layout.py` | Fester Kopf (Stylesheet) |
| `prc_messung.py` | Stichproben, Mittel und Standardfehler, Chi-Quadrat-Läufe, Dekoder-Kosten |
| `prc_presets.py` | Permalink, Presets (Schnellstart in der Seitenleiste), Zufalls-Seed-Button |
| `prc_rng.py` | SplitMix64 (Kopie der Vorlage) |
| `prc_sampler.py` | Prüfer-, Gradvektor-, Zufallsanhänge-, Aldous–Broder- und Wilson-Sampler |
| `prc_tabellen.py` | liest `prc_eingefroren.json` |
| `prc_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `prc_zaehlen.py` | Zählformeln, exakte Höhe, Chi-Quadrat, Kostenformeln |
| `prc_eingefroren.json` | eingefrorene Messtabellen |
| `tools/prc_make_tables.py` | Erzeuger der Tabellen (`--check`) |
| `requirements-dev.txt` | Laufzeit plus pytest, scipy, networkx |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Tests wie oben |

## Bewusst nicht umgesetzt

Spannbäume eines gegebenen Netzes (Matrix-Baum-Satz), Zählung von Bäumen nach Form (nicht beschriftet), Zeit- und Speichermessungen, Aufzählung für n über 8.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).

"""Prüfer-Code: Bäume kodieren, zählen und gleichverteilt würfeln - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Der Prüfer-Code ordnet jedem beschrifteten Baum auf n Knoten eine Folge aus n-2 Zahlen zu und umgekehrt. Die Demo prüft die Zuordnung gegen die Aufzählung aller Bäume,
zählt Bäume zu vorgegebenen Graden, würfelt gleichverteilte Zufallsbäume und misst Höhe und Kosten (Zufallszahlen, Zugriffe).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)  # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import prc_constants as C
import prc_evaluation as EV
import prc_tabellen as T
import prc_visualization as V
import prc_zaehlen as Z
from prc_layout import dunkles_design, kopf_css
from prc_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)  # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Prüfer-Code – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _code(n, code_text, seed):
    return EV.analyse_code(n, code_text, seed)


@st.cache_data(show_spinner=False)
def _fakten(n):
    return EV.aufzaehlung_fakten(n)


@st.cache_data(show_spinner=False)
def _zufallscodes(n, seed):
    return EV.zufallscodes_geprueft(n, seed)


@st.cache_data(show_spinner=False)
def _grad(text, seed):
    return EV.analyse_grad(text, seed)


@st.cache_data(show_spinner=False)
def _zufallsbaum(generator, n, baeume, seed):
    return EV.analyse_zufallsbaum(generator, n, baeume, seed)


@st.cache_data(show_spinner=False)
def _anhaengen(n, seed):
    return EV.analyse_anhaengen(n, seed)


@st.cache_data(show_spinner=False)
def _hoehe(n, seed):
    return EV.analyse_hoehe(n, seed)


@st.cache_data(show_spinner=False)
def _kosten(n, seed):
    return EV.analyse_kosten(n, seed)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in prc_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔢 Prüfer-Code: Bäume kodieren, zählen und gleichverteilt würfeln")
st.markdown(
    """
Ein **Baum** auf n beschrifteten Knoten ist ein Netz mit n−1 Kanten ohne Kreis. Der **Prüfer-Code** (englisch Prüfer sequence) schreibt jeden solchen Baum als Folge von nur n−2 Zahlen auf,
und jede solche Folge gehört zu genau einem Baum. Daraus folgen die Zahl der Bäume (n^(n−2)), der Zusammenhang zwischen Knotengrad und Häufigkeit im Code und ein Zufallsbaum aus n−2 Würfen,
der unter allen Bäumen auf dem vollständigen Graphen gleichverteilt ist. Gezählt werden immer **beschriftete** Bäume (die Knoten haben Namen).

Anwendungsbeispiel: n erfundene Standorte sollen mit n−1 Leitungen so verbunden werden, dass jeder jeden erreicht. Wie viele solche Netze gibt es, wie zieht man eines gleichverteilt zufällig,
und was kostet das Würfeln? Alle Daten sind erfunden, die Demo gibt keine Beratung.

Eine Kurzfassung ohne Formeln öffnet „💬 In einfachen Worten“. Weiter unten: fünf weitere Abschnitte mit Messungen (**🔬 Experiment 2 bis 6**), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/pruefer-code-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Netz aus Leitungen, das alle Orte verbindet und keinen Ring enthält, heißt **Baum**. Der **Prüfer-Code** schreibt so ein Netz als kurze Zahlenfolge auf: Man streicht immer wieder den Ort mit der kleinsten Nummer, der nur an einer Leitung hängt, und notiert, woran er hing. Aus der Zahlenfolge lässt sich das Netz eindeutig zurückgewinnen. Das ist der Satz von Prüfer: Wenn jede Verbindung erlaubt ist, gehört zu jedem Netz genau eine Folge und zu jeder Folge genau ein Netz. Das nutzt die Demo zum Zählen und zum Würfeln: Wird die Folge zufällig gewürfelt, ist jedes Netz gleich wahrscheinlich. Verglichen wird, wie viele Zufallszahlen das Würfeln kostet, auch gegen Verfahren, die zufällig durch das Netz wandern, und gegen ein scheinbar faires Verfahren, das nicht gleichverteilt ist. Gezählt werden Zufallszahlen und Zugriffe, keine Zeit.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/pruefer-code-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert der Prüfer-Code", expanded=True):
    st.markdown(
        """
1. **Kodieren:** n−2-mal das kleinste **Blatt** (Knoten mit nur einem Nachbarn) entfernen und seinen Nachbarn aufschreiben. Die zwei Knoten, die zuletzt übrig bleiben, schreibt man nicht auf.
2. **Dekodieren:** Schritt i verbindet den kleinsten Knoten, der weder schon entfernt wurde noch im Rest des Codes steht, mit dem i-ten Eintrag; zuletzt werden die zwei übrigen Knoten verbunden.
3. **Warum das funktioniert:** Ein Knoten mit Grad d steht genau (d−1)-mal im Code, ein Knoten ohne Eintrag im Rest ist ein Blatt. Deshalb ist das kleinste Blatt beim Dekodieren eindeutig bestimmt,
   und aus n^(n−2) möglichen Codes werden n^(n−2) verschiedene Bäume. Der Code hängt an den Namen der Knoten: wer die Knoten umbenennt, bekommt einen anderen Code.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**1 · Code und Baum**")
    n = st.slider("Knoten n", *bounds("n_slider"), key="n_slider", help="Wie viele beschriftete Knoten der Baum hat (Aufzählung aller Bäume bis n = 7 live, n = 8 eingefroren).")
    code_text = st.text_input("Code (leer = Zufallscode)", key="code_input", help="n−2 Zahlen aus 1..n, durch Komma getrennt, z. B. 3,3,4,4. Leer: ein Zufallscode aus dem Zufalls-Seed.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1, help="Bestimmt den Zufallscode und alle gezogenen Stichproben der Abschnitte 2 bis 6.")
    st.button("🎲 Neuen Zufalls-Seed", width="stretch", on_click=randomize_seed)
    st.markdown("**2 · Gradvektor**")
    grad_text = st.text_input("Grad der Knoten 1..n", key="grad_input", help=f"Ein Grad je Knoten, durch Komma getrennt (2 bis {C.GRAD_N_MAX} Knoten), z. B. 1,1,3,3,1,1. Die Summe muss 2n−2 sein.")
    st.markdown("**3 · Zufallsbaum**")
    generator = st.selectbox("Verfahren", C.GENERATOREN, key="generator_select", help="Prüfer, Aldous-Broder und Wilson ziehen gleichverteilte Bäume; Zufallsanhängen nicht (Falle).")
    n_zb = st.slider("Knoten n", *bounds("n_zb_slider"), key="n_zb_slider", help="Knoten der gezogenen Bäume.")
    baeume = st.slider("Bäume", *bounds("baeume_slider"), key="baeume_slider", help="Wie viele Bäume gezogen werden.")
    st.markdown("**4 · Zufallsanhängen**")
    n_anh = st.slider("Knoten n", *bounds("n_anh_slider"), key="n_anh_slider", help="Aufzählung aller Bäume und aller Elternvektoren.")
    st.markdown("**5 · Höhe**")
    n_hoehe = st.slider("Knoten n", *bounds("n_hoehe_slider"), key="n_hoehe_slider", help="Exakte mittlere Höhe und eine live gezogene Stichprobe von 200 Bäumen; die eingefrorene Tabelle darunter hat eigene, größere Stichproben je Zeile.")
    st.markdown("**6 · Kosten**")
    n_kosten = st.slider("Knoten n", *bounds("n_kosten_slider"), key="n_kosten_slider", help="Zufallszahlen je Baum für Prüfer, Wilson, Aldous-Broder und Zugriffe der Dekoder.")

sync_query_params({"n_slider": int(n), "code_input": code_text, "seed_input": int(seed), "grad_input": grad_text, "generator_select": generator, "n_zb_slider": int(n_zb),
                   "baeume_slider": int(baeume), "n_anh_slider": int(n_anh), "n_hoehe_slider": int(n_hoehe), "n_kosten_slider": int(n_kosten)})

settings = EV.Settings(int(n), code_text, int(seed), grad_text, generator, int(n_zb), int(baeume), int(n_anh), int(n_hoehe), int(n_kosten))

# ====================================================================================================================== 1 Code und Baum

st.markdown("## 🎯 Ergebnis: Code und Baum")
a = _code(settings.n, settings.code, settings.seed)
if a.ok:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Code (n−2 Einträge)", "(" + ", ".join(str(v) for v in a.code) + ")" if a.code else "leer", delta=a.quelle, delta_color="off")
    m2.metric("Kanten", f"{len(a.kanten)}", delta=f"n − 1 mit n = {a.n}", delta_color="off")
    m3.metric("Grade der Knoten 1..n", ", ".join(str(g) for g in a.grade), delta="1 + Häufigkeit im Code", delta_color="off")
    m4.metric("Codes in der Form dieses Baums", EV.ganz(a.codes_form), delta=f"n!/|Aut| mit |Aut| = {a.aut}", delta_color="off")
    st.plotly_chart(V.build_baum(a.kanten, a.n, a.code), width="stretch", key="baum")
    st.caption("Knoten 1 steht als Wurzel oben (nur für die Zeichnung; der Baum selbst hat keine Wurzel). Orange: Blätter (Grad 1), grün: innere Knoten.")
    st.markdown("**Schritt-Tabelle des Dekodierens** (wörtlich nach der Definition, ohne Gradfeld):")
    st.dataframe(
        [{"Schritt": r["schritt"], "Eintrag cᵢ": "–" if r["eintrag"] is None else str(r["eintrag"]), "Rest des Codes": ", ".join(str(v) for v in r["rest"]) or "–",
          "Kleinster Knoten, der weder entfernt noch im Rest steht": r["blatt"], "Kante": f"{r['kante'][0]}–{r['kante'][1]}"} for r in a.tabelle],
        hide_index=True, width="stretch",
    )
    st.caption(f"Rückweg: Kodieren des gezeichneten Baums gibt wieder ({', '.join(str(v) for v in a.code)}): {'ja' if a.hin_zurueck else 'NEIN'}. "
               f"Umbenennen (Knoten i heißt n+1−i) ergibt den Code ({', '.join(str(v) for v in a.umbenannt_code)}), "
               f"{'also einen anderen Code' if a.umbenannt_anders else 'hier denselben Code (die Umbenennung ändert diesen Baum nicht)'}: der Code hängt an den Namen.")
    d1, d2, d3 = st.columns(3)
    d1.metric("Decoder naiv (Lehrbuch)", f"{EV.ganz(a.naiv)} Zugriffe", delta="Gradfeld, kleinstes Blatt immer von vorn gesucht", delta_color="off")
    d2.metric("Decoder mit Zeiger", f"{EV.ganz(a.zeiger)} Zugriffe", delta=f"6n − 9 = {Z.zeiger_zugriffe(a.n)}", delta_color="off")
    d3.metric("Decoder mit Heap", f"{EV.ganz(a.heap)} Vergleiche", delta="andere Einheit, nicht gegen die Zugriffe", delta_color="off")

st.markdown("## ❓ Kernfrage: Stimmt die Zuordnung Code ↔ Baum?")
fakten = _fakten(settings.n)
zufall = None if fakten is not None or not a.ok else _zufallscodes(settings.n, settings.seed)
kind, text = EV.verdict_code(a, fakten, zufall)
getattr(st, kind)(text)
with st.expander("Warum zwei Prüfungen (Menge und Hin und zurück)?"):
    for nn in (4, 5):
        kind, text = EV.verdict_falscher_decoder(nn)
        getattr(st, kind)(text)
    st.caption("Der falsche Decoder ist nur für diese Gegenprobe da und kommt in keinem Ergebnis der Demo vor.")

st.markdown("---")

# ====================================================================================================================== 2 Gradvektor

st.subheader("🔬 Experiment 2: Wie viele Bäume gehören zu einem Gradvektor?")
st.caption("Zählweise: beschriftete Bäume; Gradvektor = Grad jedes benannten Knotens. Knoten i steht (dᵢ−1)-mal im Code; die Zahl der Bäume zu (d₁..dₙ) ist (n−2)!/∏(dᵢ−1)!. "
           f"Gezogen wird, indem die Einträge des Codes gemischt werden (Fisher–Yates mit dem SplitMix64 des Zufalls-Seeds), {C.GRAD_ZIEHUNGEN} Ziehungen.")
g = _grad(settings.grad, settings.seed)
kind, text = EV.verdict_grad(g)
getattr(st, kind)(text)
if g.gueltig and 2 <= g.anzahl <= 130:
    st.plotly_chart(V.build_grad_haeufigkeit(g.haeufigkeiten, g.erwartet, g.sd), width="stretch", key="grad_bar")
    st.caption("Balken: wie oft jeder Baum in den Ziehungen vorkam, absteigend sortiert; orange Linie: Erwartung bei Gleichverteilung, Band: ± 2 Standardabweichungen. "
               "Die Gleichverteilung folgt aus dem Mischen (jede Anordnung der Einträge entsteht aus gleich vielen Indexfolgen); die Häufigkeiten sind eine Kontrolle, kein Beweis.")
if g.gueltig:
    st.markdown("**Ein gezogener Baum zu diesem Gradvektor:**")
    st.plotly_chart(V.build_baum(g.beispiel, len(g.d)), width="stretch", key="grad_baum")

st.markdown("---")

# ====================================================================================================================== 3 Zufallsbaum

st.subheader("🔬 Experiment 3: Zufallsbaum aus n−2 Würfen")
st.caption("Zählweise: gleichverteilt beschriftet. Verglichen werden drei Größen mit ihren exakten Erwartungen (Grad von Knoten 1: 1 + Binomial(n−2, 1/n); Blätter: n(1 − 1/n)^(n−2); Höhe ab Knoten 1 in Kanten, "
           f"Abschnitt 5). z = (Mittel − Erwartung) / Standardfehler; |z| ≥ {C.Z_SCHWELLE:.0f} gilt als Abweichung. Zufallszahl = ein Aufruf des SplitMix64.")
with st.spinner(f"Ziehe {settings.baeume_zb} Bäume mit n = {settings.n_zb} (dauert einige Sekunden) …"):
    zb = _zufallsbaum(settings.generator, settings.n_zb, settings.baeume_zb, settings.seed)
st.plotly_chart(V.build_zufallsbaum(zb), width="stretch", key="zufallsbaum")
st.caption("Balken: gezogene Häufigkeit; Rauten: exakt erwartete Häufigkeit gleichverteilter Bäume (Grad 1 + Binomial, Blattzahl aus Stirling-Zahlen).")
kind, text = EV.verdict_zufallsbaum(zb)
getattr(st, kind)(text)

st.markdown("**Falle: ein Chi-Quadrat-Test lehnt auch richtige Sampler ab.**")
st.caption("Eingefroren (`tools/prc_make_tables.py`): n = 5, also 125 mögliche Bäume; je Lauf 125.000 Ziehungen, 20 Läufe je Verfahren mit vorab festgelegten Zufalls-Seeds. "
           "Die eigene Chi-Quadrat-Funktion stimmt mit `scipy.stats.chi2.sf` überein (Test).")
chi_tab = T.lade()["chi"]
st.plotly_chart(V.build_chi(chi_tab), width="stretch", key="chi")
zus = EV.chi_zusammenfassung(chi_tab)
st.dataframe(
    [{"Verfahren": v, "Läufe": z["laeufe"], "Läufe mit p < 0,05": z["unter_005"], "kleinstes p": EV.dz(z["kleinstes"], 3), "Median p": EV.dz(z["median"], 3),
      "Läufe mit p < 0,001": z["unter_0001"]} for v, z in zus.items()], hide_index=True, width="stretch",
)
kind, text = EV.verdict_chi(chi_tab)
getattr(st, kind)(text)

st.markdown("---")

# ====================================================================================================================== 4 Zufallsanhängen

st.subheader("🔬 Experiment 4: Falle Zufallsanhängen")
st.caption("Zufallsanhängen: Knoten i = 2..n wählt gleichverteilt einen früheren Knoten als Elternknoten. Zählweise: beschriftete Bäume; erreichbar sind nur die (n−1)! Bäume, "
           "in denen die Knotennummern auf jedem Weg von Knoten 1 aus aufsteigen. Aufzählung aller Bäume und aller Elternvektoren.")
an = _anhaengen(settings.n_anh, settings.seed)
st.plotly_chart(V.build_anhaengen(an.profil, an.n), width="stretch", key="anhaengen")
kind, text = EV.verdict_anhaengen(an)
getattr(st, kind)(text)
st.caption("Wie weit Höhe und Grad der Zufallsanhänge-Bäume von den gleichverteilten abweichen, zeigt Experiment 3 mit dem Verfahren „Zufallsanhängen“ (z-Werte).")

st.markdown("---")

# ====================================================================================================================== 5 Höhe

st.subheader("🔬 Experiment 5: Die Höhe wächst langsam")
st.caption("Voraussetzung: gleichverteilter beschrifteter Baum, Höhe in Kanten ab Knoten 1 (bei gleichverteilten Bäumen wie ab einer zufälligen Wurzel). Exakt aus R_h(x) = x·exp(R_(h−1)(x)); "
           "die Stichprobe zieht Prüfer-Bäume. Nach Rényi und Szekeres (1967) wächst die mittlere Höhe für große n wie √(2πn); in den Zeilen der Tabelle liegt der exakte Wert darunter.")
live = _hoehe(settings.n_hoehe, settings.seed)
tab_h = EV.tabelle_hoehe()
st.plotly_chart(V.build_hoehe(T.lade()["kurve"], tab_h), width="stretch", key="hoehe")
kind, text = EV.verdict_hoehe(live)
getattr(st, kind)(text)
st.markdown("**Eingefrorene Tabelle** (Prüfer-Bäume, Zufalls-Seeds je Zeile getrennt; exakt = erzeugende Funktion, kein Baum erzeugt):")
st.dataframe(
    [{"n": EV.ganz(r["n"]), "Bäume": EV.ganz(r["baeume"]), "Höhe exakt": EV.dz(r["hoehe_exakt"], 2), "Höhe Stichprobe (SE)": f"{EV.dz(r['hoehe_stichprobe'], 2)} ({EV.dz(r['hoehe_se'], 2)})",
      "z": EV.dz(r["z_hoehe"], 2), "exakt ÷ √(2πn)": EV.dz(r["quotient_exakt"], 3), "Blattanteil (exakt)": f"{EV.dz(r['blattanteil'], 4)} ({EV.dz(r['blattanteil_exakt'], 4)})"}
     for r in tab_h], hide_index=True, width="stretch",
)

st.markdown("---")

# ====================================================================================================================== 6 Kosten

st.subheader("🔬 Experiment 6: Was kostet das Würfeln auf dem vollständigen Graphen?")
st.caption("Zwei Tabellen, jede in ihrer Einheit. Tabelle 1: Zufallszahlen je Baum (ein Aufruf des SplitMix64), Mittel über die Bäume der Zeile; Wilson mit fester Wurzel, Aldous-Broder mit festem Start. "
           "Tabelle 2: Kosten der Dekoder, die der Prüfer-Sampler zusätzlich braucht (Zugriffe auf das Gradfeld; Heap-Vergleiche gesondert). Die Verfahren rechnen je Zufallszahl verschieden viel.")
with st.spinner(f"Ziehe {C.KOSTEN_BAEUME} Bäume je Verfahren (dauert einige Sekunden) …"):
    lk = _kosten(settings.n_kosten, settings.seed)
kind, text = EV.verdict_kosten(lk)
getattr(st, kind)(text)
kz = EV.tabelle_kosten()
st.plotly_chart(V.build_kosten(kz), width="stretch", key="kosten")
st.markdown("**Tabelle 1 (eingefroren): Zufallszahlen je Baum**")
st.dataframe(
    [{"n": EV.ganz(r["n"]), "Bäume": EV.ganz(r["baeume"]), "Prüfer (n−2)": EV.dz(r["Prüfer"]["mittel"], 0),
      "Wilson Mittel (SE)": f"{EV.dz(r['Wilson']['mittel'], 2)} ({EV.dz(r['Wilson']['se'], 2)})", "Wilson Formel 2(n−1)²/n": EV.dz(r["Wilson"]["formel"], 2),
      "Aldous-Broder Mittel (SE)": f"{EV.dz(r['Aldous-Broder']['mittel'], 1)} ({EV.dz(r['Aldous-Broder']['se'], 1)})", "AB Formel (n−1)·H(n−1)": EV.dz(r["Aldous-Broder"]["formel"], 1),
      "Wilson ÷ Prüfer": EV.dz(r["wilson_zu_pruefer"], 2), "AB ÷ Prüfer": EV.dz(r["ab_zu_pruefer"], 2)} for r in kz], hide_index=True, width="stretch",
)
st.markdown("**Tabelle 2 (eingefroren): Kosten der Dekoder**")
dk = EV.tabelle_dekoder()
st.plotly_chart(V.build_dekoder(dk), width="stretch", key="dekoder")
st.dataframe(
    [{"n": EV.ganz(r["n"]), "Codes": r["codes"], "naiv Zugriffe (Mittel)": EV.ganz(round(r["naiv_mittel"])), "naiv ÷ n²": EV.dz(r["naiv_zu_n2"], 3),
      "Zeiger Zugriffe (kleinste bis größte)": f"{r['zeiger_min']} bis {r['zeiger_max']}", "Heap Vergleiche ÷ (n·log₂ n), Zufallscodes": EV.dz(r["heap_zu_nlog"], 2),
      "Heap beim Stern-Code": EV.dz(r["stern_heap_zu_nlog"], 2), "Heap beim Pfad-Code": EV.dz(r["pfad_heap_zu_nlog"], 2)} for r in dk], hide_index=True, width="stretch",
)
kind, text = EV.verdict_dekoder()
getattr(st, kind)(text)

st.markdown("---")

# ====================================================================================================================== Grenzen

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Gemessen oder geprüft |
|---|---|---|
| **Der Graph ist vollständig (K_n).** Der Prüfer-Sampler zieht jeden Baum auf den n Knoten, auch mit Kanten, die im Netz fehlen. | Auf einem Netz ohne alle Kanten sind die gezogenen Bäume keine Spannbäume des Netzes; dafür eignen sich zum Beispiel Wilson oder Aldous-Broder auf dem Netz (Demo `random-spanning-tree-demo`). | Kosten nur auf K_n gemessen (Experiment 6). |
| **Gleichverteilt über beschriftete Bäume.** Gleichverteilt sind die n^(n−2) benannten Bäume, nicht die Formen. | Bäume mit vielen Symmetrien haben weniger Codes: bei n = 5 hat der Stern 5, jede der beiden anderen Formen 60 Codes. | Aufzählung n = 5 bis 7 (Experiment 1, README). |
| **„Zufallsanhängen“ ist gleichverteilt.** Es ist es nicht. | Erreichbar sind nur (n−1)! von n^(n−2) Bäumen; Höhe und Grad weichen ab. | Experiment 3 und 4. |
| **Ein Chi-Quadrat-Test mit p < 0,05 beweist einen Fehler.** Er tut es nicht. | Ein richtiger Sampler fällt in etwa 1 von 20 Läufen durch. | Reihe von 20 vorab festgelegten Zufalls-Seeds (Experiment 3). |
| **Die Höhe wächst wie √n.** Gilt erst für große n. | Bei n = 8 ist das Verhältnis zu √(2πn) 0,60, bei n = 100 0,87 (exakt). | Experiment 5, exakt gerechnet. |
| **Der Zeiger-Decoder braucht 6n − 9 Zugriffe.** Geprüft für alle Codes bis n = 8, kein Beweis für alle n. | Die Zählung ist keine Wanduhrzeit und keine Speichermessung. | Aufzählung n ≤ 8, Zufallscodes und Stern-/Pfad-Code bis n = 10.000. |
| **Weniger Zufallszahlen heißt weniger Arbeit.** Tut es nicht. | Der Prüfer-Sampler muss danach dekodieren; die Verfahren rechnen je Zufallszahl verschieden viel. | Nur Zufallszahlen und Zugriffe getrennt gezählt, keine Zeit. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/pruefer-code-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein Baum $T$ auf den beschrifteten Knoten $1,\dots,n$, gesucht sind sein Code und die Umkehrung. Unten stehen die Symbole der Formeln.

| Symbol | Bedeutung |
|---|---|
| $T_i$ | Baum nach $i-1$ Entfernungsschritten ($T_1 = T$) |
| $\ell_i$ | das kleinste Blatt von $T_i$ |
| $c_i$ | der einzige Nachbar von $\ell_i$ in $T_i$ (der $i$-te Eintrag des Codes) |
| $d_v$ | Grad von Knoten $v$ in $T$ |
| $k$, $S(m,j)$ | Zahl der Blätter; Stirling-Zahl zweiter Art |
| $\mathrm{Bin}(m, p)$ | Binomialverteilung mit $m$ Versuchen und Erfolgswahrscheinlichkeit $p$ |
| $R_h(x)$, $H$ | erzeugende Funktion der Wurzelbäume mit Höhe höchstens $h$; Höhe des Baums ab Knoten 1 (in Kanten) |
| $K_n$, $H_m$ | vollständiger Graph auf $n$ Knoten; harmonische Zahl $H_m = 1 + \tfrac12 + \dots + \tfrac1m$ |
| $N$, $N_T$ | Zahl der Ziehungen, Häufigkeit des Baums $T$ unter den Ziehungen |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/pruefer-code-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Gegeben:** $n \ge 2$ Knoten $1,\dots,n$ und ein Baum $T$ (zusammenhängend, $n-1$ Kanten, kreisfrei). **Gesucht:** der Code $c(T) = (c_1,\dots,c_{n-2})$ mit $c_i \in \{1,\dots,n\}$ und die Umkehrung.

| Symbol | Bedeutung |
|---|---|
| $T_i$ | Baum nach $i-1$ Entfernungsschritten ($T_1 = T$) |
| $\ell_i$ | das kleinste Blatt von $T_i$ |
| $c_i$ | der einzige Nachbar von $\ell_i$ in $T_i$ |
| $d_v$ | Grad von Knoten $v$ in $T$ |
| $N$, $N_T$ | Zahl der Ziehungen, Häufigkeit des Baums $T$ |

**Kodieren:**

$$\ell_i = \min\{v : \deg_{T_i}(v) = 1\}, \qquad c_i = \text{Nachbar von } \ell_i \text{ in } T_i, \qquad T_{i+1} = T_i - \ell_i .$$

**Dekodieren:**

$$\ell_i = \min\{v \notin \{\ell_1,\dots,\ell_{i-1}\} : v \notin \{c_i,\dots,c_{n-2}\}\}, \qquad \text{Kante } \{\ell_i, c_i\}; \quad \text{zuletzt die zwei übrigen Knoten.}$$

**Grad und Häufigkeit:**

$$d_v = 1 + |\{i : c_i = v\}| .$$

**Zahl der Bäume** (Satz von Cayley, hier bis n = 8 gegen die Aufzählung geprüft) und zu einem Gradvektor:

$$\#\{T\} = n^{\,n-2}, \qquad \#\{T : \deg(v) = d_v \ \forall v\} = \frac{(n-2)!}{\prod_{v=1}^{n} (d_v - 1)!} .$$

**Blätter und Grad eines festen Knotens** (aus dem Code: Blätter sind die Knoten, die darin fehlen; hier gegen die Aufzählung geprüft; $S$ ist die Stirling-Zahl zweiter Art):

$$\#\{T : k \text{ Blätter}\} = \binom{n}{k}\, S(n-2,\, n-k)\,(n-k)!, \qquad d_v - 1 \sim \mathrm{Bin}\!\left(n-2,\ \tfrac1n\right) .$$

**Höhe $H$ ab Knoten 1** (Kanten; eigene Rechnung über die erzeugende Funktion der Wurzelbäume mit Höhe höchstens $h$):

$$R_0(x) = x, \qquad R_h(x) = x\, e^{R_{h-1}(x)}, \qquad P(H \le h) = \frac{n!\,[x^n]\,R_h(x)}{n^{\,n-1}}, \qquad \mathbb{E}[H] = \sum_{h \ge 0} P(H > h) .$$

**Zufallszahlen je Baum auf $K_n$** (Prüfer genau, die beiden anderen als Erwartung; $H_m$ ist die harmonische Zahl):

$$n - 2, \qquad \frac{2(n-1)^2}{n} \ \text{(Wilson)}, \qquad (n-1)\,H_{n-1} \ \text{(Aldous-Broder)} .$$

**Chi-Quadrat-Statistik** mit $N$ Ziehungen über alle $n^{n-2}$ Bäume:

$$\chi^2 = \sum_{T} \frac{\bigl(N_T - N/n^{\,n-2}\bigr)^2}{N/n^{\,n-2}} \quad \text{mit } n^{\,n-2}-1 \text{ Freiheitsgraden.}$$

Alle Größen gelten für **beschriftete** Bäume. Die Formel für Aldous-Broder gilt für alle n: Sind j Knoten besucht, ist der nächste Schritt mit Wahrscheinlichkeit (n−j)/(n−1) neu, und die Wartezeiten summieren sich zu (n−1)·H(n−1).
Die Formel für Wilson ist für n = 3 bis 6 über die Zustandsketten exakt gelöst (Test), darüber nur gegen Messungen gehalten.

**Literatur:** Paulden und Smith (2007, Electronic Journal of Combinatorics 14, R55) zum Code und zum Dekodieren in linearer Zeit (der dort untersuchte Algorithmus D nach Cho u. a. liest den Code von rechts nach links); sie nennen Cayley (1889) zu $n^{n-2}$ und Prüfer (1918) zum Code. Rényi und Szekeres (1967) zur Höhe.
Die Messungen, die Zählweise der Zugriffe und der Zeiger-Decoder dieser Demo sind eigene Umsetzungen.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)

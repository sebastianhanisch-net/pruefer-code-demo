"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und faehrt jeden Slider an seine Grenzen und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "▶"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    labels = [s.label for s in _fresh_app().slider]
    assert labels, "keine Slider gefunden"
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


# ---------------------------------------------------------------------------------------------------------------------- zusätzliche Tests (unter der Vorlage)

def _texte(at):
    return " ".join([m.value for m in at.markdown] + [s.value for s in at.subheader] + [s.value for s in at.success] + [i.value for i in at.info]
                    + [w.value for w in at.warning] + [e.value for e in at.error])


def test_standardansicht_zeigt_handbeispiel_und_alle_abschnitte():
    at = _fresh_app()
    text = _texte(at)
    assert any(m.value == "(3, 3, 4, 4)" for m in at.metric)
    for kopf in ("Experiment 2", "Experiment 3", "Experiment 4", "Experiment 5", "Experiment 6", "Wo die Annahmen enden"):
        assert kopf in text, kopf
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"
    assert any(e.label == "So funktioniert der Prüfer-Code" for e in at.expander)


def test_textfelder_mit_unsinn_stuerzen_nicht_ab():
    for code, grad in (("", ""), ("x", "1,x"), ("0,1,2,3", "2,2,2,2,2"), ("1,1,1,1", "1,1,1,1,1,1,1,1,1,1,1,1,1,1"), ("9" * 500, "1"), ("3,3,4,4", "1,1,1,6,1,1,1")):
        at = _fresh_app()
        at.sidebar.text_input(key="code_input").set_value(code)
        at.sidebar.text_input(key="grad_input").set_value(grad).run(timeout=TIMEOUT)
        assert not at.exception, (code, grad, [str(e) for e in at.exception])


def test_n_und_code_zusammen_an_den_raendern():
    for n, code in ((3, "2"), (3, "1"), (12, ""), (4, "1,1"), (4, "4,4"), (7, "")):
        at = _fresh_app()
        at.sidebar.slider(key="n_slider").set_value(n)
        at.sidebar.text_input(key="code_input").set_value(code).run(timeout=TIMEOUT)
        assert not at.exception, (n, code, [str(e) for e in at.exception])


def test_jedes_verfahren_im_selectbox_laeuft():
    for v in ("Prüfer", "Aldous-Broder", "Wilson", "Zufallsanhängen"):
        at = _fresh_app()
        at.sidebar.selectbox(key="generator_select").set_value(v).run(timeout=TIMEOUT)
        assert not at.exception, (v, [str(e) for e in at.exception])

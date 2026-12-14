"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Jeder Regler der Seitenleiste steht in SETTING_SPECS (tests/test_layout.py prüft das): Zahlen mit Grenzen, Text (Code, Gradvektor) und Auswahl (Verfahren)."""

import random
from dataclasses import dataclass

import streamlit as st

import prc_constants as C

TEXT_MAX = 400


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None


SETTING_SPECS = {
    "n_slider": SettingSpec("n", int, C.DEFAULT_N, C.N_MIN, C.N_MAX),
    "code_input": SettingSpec("code", str, C.DEFAULT_CODE),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "grad_input": SettingSpec("grad", str, C.DEFAULT_GRAD),
    "generator_select": SettingSpec("gen", str, C.DEFAULT_GENERATOR, options=C.GENERATOREN),
    "n_zb_slider": SettingSpec("nzb", int, C.DEFAULT_N_ZB, C.N_ZB_MIN, C.N_ZB_MAX),
    "baeume_slider": SettingSpec("bzb", int, C.DEFAULT_BAEUME, C.BAEUME_MIN, C.BAEUME_MAX),
    "n_anh_slider": SettingSpec("nanh", int, C.DEFAULT_N_ANH, C.N_ANH_MIN, C.N_ANH_MAX),
    "n_hoehe_slider": SettingSpec("nh", int, C.DEFAULT_N_HOEHE, C.N_HOEHE_MIN, C.N_HOEHE_MAX),
    "n_kosten_slider": SettingSpec("nk", int, C.DEFAULT_N_KOSTEN, C.N_KOSTEN_MIN, C.N_KOSTEN_MAX),
}
PRESET_KEYS = {"n": "n_slider", "code": "code_input", "seed": "seed_input", "grad": "grad_input", "generator": "generator_select", "n_zb": "n_zb_slider",
               "baeume_zb": "baeume_slider", "n_anh": "n_anh_slider", "n_hoehe": "n_hoehe_slider", "n_kosten": "n_kosten_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def begrenzen(spec, value):
    """Wert auf die Grenzen bzw. Auswahl des Reglers bringen; None, wenn er nicht zu retten ist (dann gilt der Standard)."""
    if spec.options is not None:
        return value if value in spec.options else None
    if spec.caster is str:
        return str(value)[:TEXT_MAX]
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            value = begrenzen(spec, value)
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler, auch den, zu dem das Preset nichts sagt (Standardwert): die Hervorhebung muss zum angezeigten Fall passen."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State. Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS,
    dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)

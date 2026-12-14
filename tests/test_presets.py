"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, jedes Preset zeigt, was sein Name sagt."""

import pytest

import prc_constants as C
import prc_evaluation as ev
import prc_presets as P
from prc_baum import ist_baum


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_regler_grenzen():
    for name, preset in C.PRESETS.items():
        for key, state_key in P.PRESET_KEYS.items():
            spec = P.SETTING_SPECS[state_key]
            wert = preset[key]
            if spec.options is not None:
                assert wert in spec.options, (name, key)
            elif spec.caster is str:
                assert isinstance(wert, str) and len(wert) <= P.TEXT_MAX
            else:
                assert spec.lo <= wert <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert ev.Settings(**C.PRESETS["Handbeispiel n = 6"]) == ev.Settings()
    assert next(iter(C.PRESETS)) == "Handbeispiel n = 6"


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_begrenzen_zieht_werte_auf_die_grenzen_und_verwirft_unbekannte_auswahl():
    assert P.begrenzen(P.SETTING_SPECS["n_slider"], 99) == C.N_MAX and P.begrenzen(P.SETTING_SPECS["n_slider"], -5) == C.N_MIN
    assert P.begrenzen(P.SETTING_SPECS["seed_input"], 10**12) == C.SEED_MAX
    assert P.begrenzen(P.SETTING_SPECS["generator_select"], "Unsinn") is None and P.begrenzen(P.SETTING_SPECS["generator_select"], "Wilson") == "Wilson"
    assert len(P.begrenzen(P.SETTING_SPECS["code_input"], "1," * 1000)) == P.TEXT_MAX


# ---------------------------------------------------------------------------------------------------------------------- jedes Preset zeigt, was sein Name sagt

def _s(name):
    return ev.Settings(**C.PRESETS[name])


def test_preset_handbeispiel_zeigt_den_code_3_3_4_4():
    s = _s("Handbeispiel n = 6")
    a = ev.analyse_code(s.n, s.code, s.seed)
    assert a.ok and a.code == (3, 3, 4, 4) and a.naiv == 43 and a.zeiger == 27 and a.hin_zurueck and a.codes_form == 90 and a.aut == 8
    assert ev.verdict_code(a, ev.aufzaehlung_fakten(s.n))[0] == "success"
    assert ev.analyse_grad(s.grad, s.seed).anzahl == 6


def test_preset_alle_baeume_bei_n_7_zaehlt_16807():
    s = _s("Alle Bäume bei n = 7")
    a = ev.analyse_code(s.n, s.code, s.seed)
    fakten = ev.aufzaehlung_fakten(s.n)
    assert a.ok and a.quelle == "Zufall" and len(a.code) == 5 and ist_baum(a.kanten, 7)
    assert fakten["baeume"] == fakten["decoder_verschieden"] == 16807 and fakten["mengen"] == 54264
    assert ev.verdict_code(a, fakten)[0] == "success"


def test_preset_ungueltiger_code_meldet_den_fehler():
    s = _s("Ungültiger Code (Gegenfall)")
    a = ev.analyse_code(s.n, s.code, s.seed)
    kind, text = ev.verdict_code(a, ev.aufzaehlung_fakten(s.n))
    assert kind == "error" and "0" in text and "1..6" in text.replace("1 bis 6", "1..6")


def test_preset_gradvektor_stern_hat_einen_baum_und_pfad_120():
    stern = ev.analyse_grad(_s("Gradvektor Stern (ein Baum, kein Spielraum)").grad, 391)
    assert stern.anzahl == 1 and stern.verschiedene == 1 and stern.aufzaehlung == 1
    pfad = ev.analyse_grad(_s("Gradvektor Pfad (120 Bäume)").grad, 391)
    assert pfad.anzahl == 120 == pfad.aufzaehlung and pfad.grade_stimmen and pfad.verschiedene <= 120
    assert ev.verdict_grad(pfad)[0] == "success"


def test_preset_aldous_broder_zeigt_keinen_unterschied():
    s = _s("Aldous-Broder statt Prüfer (kein Unterschied)")
    a = ev.analyse_zufallsbaum(s.generator, s.n_zb, s.baeume_zb, s.seed)
    assert a.generator == "Aldous-Broder" and max(abs(z) for *_, z in a.kennzahlen) < C.Z_SCHWELLE
    assert ev.verdict_zufallsbaum(a)[0] == "success"


def test_preset_zufallsanhaengen_zeigt_die_falle():
    s = _s("Zufallsanhängen statt Prüfer (Falle)")
    a = ev.analyse_zufallsbaum(s.generator, s.n_zb, s.baeume_zb, s.seed)
    assert max(abs(z) for *_, z in a.kennzahlen) >= C.Z_SCHWELLE
    assert ev.verdict_zufallsbaum(a)[0] == "warning"


def test_preset_hoehe_bei_n_300():
    s = _s("Höhe bei n = 300")
    assert s.n_hoehe == 300
    live = ev.analyse_hoehe(s.n_hoehe, s.seed)
    assert abs(live["z"]) < C.Z_SCHWELLE and 0.9 < live["quotient_exakt"] < 1.0
    assert ev.verdict_hoehe(live)[0] == "info"


def test_preset_kosten_bei_n_8():
    s = _s("Kosten bei n = 8")
    assert s.n_kosten == 8
    z = {r["verfahren"]: r for r in ev.kosten_zeilen(ev.analyse_kosten(s.n_kosten, s.seed))}
    assert z["Prüfer"]["mittel"] == 6 and z["Prüfer"]["se"] == 0
    assert z["Wilson"]["formel"] == pytest.approx(12.25) and z["Aldous-Broder"]["formel"] == pytest.approx(18.15)
    assert all(abs(r["z"]) < C.Z_SCHWELLE for r in z.values())

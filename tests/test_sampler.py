"""Die vier Sampler: nur Bäume, Gleichverteilung bei n = 4 (16 Bäume, feste Zufalls-Seeds, Schwelle p > 0,0001), Zufallszahlen je Baum, Gradvektor-Sampler, Zufallsanhängen."""

from collections import Counter
from math import factorial

import pytest

import prc_codec as K
import prc_messung as M
import prc_sampler as S
import prc_zaehlen as Z
from prc_baum import alle_baeume, grade, ist_baum
from prc_rng import SplitMix64


def _verteilung(sampler, n, ziehungen, seed):
    baeume = alle_baeume(n)
    z = S.haeufigkeiten(sampler, SplitMix64(seed), n, ziehungen, baeume)
    zahlen = [z.get(t, 0) for t in baeume]
    return zahlen, Z.chi2_sf(Z.chi2_statistik(zahlen, ziehungen / len(baeume)), len(baeume) - 1)


@pytest.mark.parametrize("name", ["Prüfer", "Aldous-Broder", "Wilson"])
def test_gleichverteilte_sampler_treffen_jeden_baum_bei_n_4_und_n_5(name):
    for n, ziehungen in ((4, 32_000), (5, 125_000 // 5)):
        zahlen, p = _verteilung(S.SAMPLER[name], n, ziehungen, S.mix_seed(7, n))
        assert min(zahlen) > 0, (name, n)
        assert p > 1e-4, (name, n, p)


def test_zufallsanhaengen_ist_bei_n_4_nicht_gleichverteilt_und_erreicht_6_von_16():
    zahlen, p = _verteilung(S.anhaengen_baum, 4, 32_000, 5)
    assert sum(1 for z in zahlen if z == 0) == 10 and p < 1e-12
    assert len(set(S.anhaengen_alle(4))) == 6 == factorial(3)


def test_zufallsanhaengen_erreichbare_zahl_und_sterne_bei_n_5():
    erreichbar = set(S.anhaengen_alle(5))
    assert len(S.anhaengen_alle(5)) == 24 == len(erreichbar) and erreichbar <= alle_baeume(5)
    sterne = [t for t in erreichbar if max(grade(t, 5)) == 4]
    assert len(sterne) == 2                                       # Mitte 1 oder 2: 2/(n-1)! gegen 5/125
    assert sum(1 for t in alle_baeume(5) if max(grade(t, 5)) == 4) == 5


def test_aufzaehlung_der_elternvektoren_ist_jeder_gleich_wahrscheinlich():
    """Jeder Baum der erreichbaren Menge entsteht aus genau einem Elternvektor: (n-1)! Vektoren, (n-1)! verschiedene Bäume."""
    for n in (3, 4, 5, 6):
        assert len(set(S.anhaengen_alle(n))) == factorial(n - 1)


def test_zufallszahlen_je_baum_und_gueltigkeit():
    for n in (2, 3, 8, 30):
        rng = SplitMix64(n)
        for name, f in S.SAMPLER.items():
            t, w = f(rng, n)
            assert ist_baum(t, n), (name, n)
            if name == "Prüfer":
                assert w == n - 2
            else:
                assert w >= n - 1
    t, w = S.anhaengen_baum(SplitMix64(1), 10)
    assert ist_baum(t, 10) and w == 9


def test_wilson_und_aldous_broder_n2():
    for f in (S.wilson, S.aldous_broder):
        t, w = f(SplitMix64(3), 2)
        assert t == frozenset({(1, 2)}) and w == 1


def test_gradvektor_sampler_trifft_alle_baeume_des_gradvektors_gleich_oft():
    d = (1, 3, 2, 2, 1, 1)                                  # (n-2)! / (2! 1! 1!) = 12 Bäume
    n = len(d)
    assert Z.anzahl_baeume_gradvektor(d) == 12
    rng = SplitMix64(S.mix_seed(8, 1))
    z = Counter()
    for _ in range(12_000):
        t, code = S.gradvektor_baum(rng, d)
        assert tuple(grade(t, n)) == d and K.codiere(t, n) == code
        z[t] += 1
    assert len(z) == 12
    zahlen = list(z.values())
    assert Z.chi2_sf(Z.chi2_statistik(zahlen, 1000.0), 11) > 1e-4


def test_gradvektor_stern_hat_nur_einen_baum():
    d = (1, 1, 1, 6, 1, 1, 1)
    rng = SplitMix64(4)
    assert len({S.gradvektor_baum(rng, d)[0] for _ in range(50)}) == 1


def test_mix_seed_ist_reihenfolgeabhaengig_und_stabil():
    assert S.mix_seed() == 0
    assert S.mix_seed(1, 2) != S.mix_seed(2, 1) and S.mix_seed(1, 2) == S.mix_seed(1, 2)
    assert S.mix_seed(0) == SplitMix64(S.GAMMA).next_u64()
    assert len({S.mix_seed(100391, a, b) for a in range(5) for b in range(5)}) == 25


def test_stichprobe_summen_sind_ganzzahlig_und_stimmen_mit_einzelziehung():
    s = M.stichprobe("Prüfer", 12, 20, 99)
    rng = SplitMix64(99)
    h = b = g = 0
    for _ in range(20):
        t, _ = S.pruefer_baum(rng, 12)
        hh, bb, gg = M.merkmale(t, 12)
        h, b, g = h + hh, b + bb, g + gg
    assert (s["hoehe"], s["blaetter"], s["grad1"], s["wuerfe"]) == (h, b, g, 20 * 10)
    assert all(isinstance(s[k], int) for k in ("hoehe", "hoehe2", "blaetter", "blaetter2", "grad1", "grad1_2", "wuerfe", "wuerfe2"))
    assert sum(s["grad1_hist"].values()) == sum(s["blatt_hist"].values()) == 20


def test_mittel_se_und_z_wert_von_hand():
    m, se = M.mittel_se(10, 30, 5)                   # Werte 0,1,2,3,4: Mittel 2, Varianz 2,5, Standardfehler wurzel(0,5)
    assert m == 2.0 and se == pytest.approx(0.5 ** 0.5)
    assert M.z_wert(3.0, 0.5, 2.0) == 2.0 and M.z_wert(2.0, 0.0, 2.0) == 0.0
    assert M.z_wert(3.0, 0.0, 2.0) == float("inf")


def test_merkmale_von_hand_h1():
    from conftest import H1_KANTEN, H1_N
    assert M.merkmale(H1_KANTEN, H1_N) == (3, 4, 1)               # Höhe ab 1, 4 Blätter, Grad von Knoten 1
    assert M.merkmale(frozenset({(1, 2)}), 2) == (1, 2, 1)

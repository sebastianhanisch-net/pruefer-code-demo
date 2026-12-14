"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import prc_constants as C
from prc_baum import grade, zeichen_layout


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
                      legend=dict(orientation="h", y=-0.22))
    return lock_axes(fig)


def build_baum(kanten, n, code=()):
    """Baum mit Knoten 1 als Wurzel (Tiefe senkrecht, Wurzel oben). Blätter (Grad 1) farbig abgesetzt; der Hover nennt Grad und Häufigkeit im Code."""
    x, y = zeichen_layout(kanten, n)
    d = grade(kanten, n)
    haeufig = {v: code.count(v) for v in range(1, n + 1)}
    fig = go.Figure()
    ex, ey = [], []
    for a, b in sorted(kanten):
        ex += [x[a], x[b], None]
        ey += [y[a], y[b], None]
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color="rgba(120,120,120,0.8)", width=2), hoverinfo="skip", showlegend=False))
    for name, farbe, auswahl in (("Blatt (Grad 1)", C.COLOR_ACCENT, [v for v in range(1, n + 1) if d[v - 1] == 1]),
                                 ("innerer Knoten", C.COLOR_MAIN, [v for v in range(1, n + 1) if d[v - 1] != 1])):
        if not auswahl:
            continue
        fig.add_trace(go.Scatter(
            x=[x[v] for v in auswahl], y=[y[v] for v in auswahl], mode="markers+text", text=[str(v) for v in auswahl], textposition="middle center",
            textfont=dict(color="white", size=14), marker=dict(size=34, color=farbe, line=dict(color="white", width=1)), name=name,
            customdata=[[d[v - 1], haeufig[v]] for v in auswahl], hovertemplate="Knoten %{text}: Grad %{customdata[0]}, %{customdata[1]}-mal im Code<extra></extra>"))
    fig.update_xaxes(visible=False, range=[min(x.values()) - 0.8, max(x.values()) + 0.8])
    fig.update_yaxes(visible=False, range=[min(y.values()) - 0.7, 0.7])
    return _base(fig, height=max(260, 90 * (1 - min(y.values())) + 80))


def build_grad_haeufigkeit(haeufigkeiten, erwartet, sd):
    """Häufigkeit je Baum (absteigend sortiert) gegen die Erwartung bei Gleichverteilung mit ±2 Standardabweichungen."""
    xs = list(range(1, len(haeufigkeiten) + 1))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=xs, y=list(haeufigkeiten), marker_color=C.COLOR_MAIN, name="gezogen", hovertemplate="Baum %{x}: %{y}-mal<extra></extra>"))
    fig.add_hline(y=erwartet, line=dict(color=C.COLOR_ACCENT, width=2), annotation_text="Erwartung", annotation_position="top left")
    fig.add_hrect(y0=max(erwartet - 2 * sd, 0), y1=erwartet + 2 * sd, fillcolor="rgba(217,95,2,0.12)", line_width=0)
    fig.update_xaxes(title_text="Baum (nach Häufigkeit sortiert)")
    fig.update_yaxes(title_text="Ziehungen")
    return _base(fig, height=300, legend=False)


def build_zufallsbaum(a):
    """Zwei Teile: Grad von Knoten 1 und Blattzahl, gezogen (Balken) gegen die exakte Erwartung (Punkte)."""
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Grad von Knoten 1", "Zahl der Blätter"), horizontal_spacing=0.12)
    gmax = min(max(list(a.grad_hist) + [1]) + 1, 14)
    gs = list(range(1, gmax + 1))
    fig.add_trace(go.Bar(x=gs, y=[a.grad_hist.get(g, 0) for g in gs], marker_color=C.COLOR_MAIN, name="gezogen", hovertemplate="Grad %{x}: %{y}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=gs, y=[a.grad_exakt.get(g, 0.0) for g in gs], mode="markers", marker=dict(color=C.COLOR_ACCENT, size=9, symbol="diamond"), name="exakt erwartet",
                             hovertemplate="Grad %{x}: erwartet %{y:.1f}<extra></extra>"), row=1, col=1)
    if a.blatt_exakt:
        zentrum = max(a.blatt_exakt, key=a.blatt_exakt.get)
        lo = max(2, zentrum - 12)
        hi = min(a.n - 1, zentrum + 12) if a.n > 2 else 2
        bs = list(range(lo, hi + 1))
        fig.add_trace(go.Bar(x=bs, y=[a.blatt_hist.get(b, 0) for b in bs], marker_color=C.COLOR_MAIN, showlegend=False, hovertemplate="%{x} Blätter: %{y}<extra></extra>"), row=1, col=2)
        fig.add_trace(go.Scatter(x=bs, y=[a.blatt_exakt.get(b, 0.0) for b in bs], mode="markers", marker=dict(color=C.COLOR_ACCENT, size=9, symbol="diamond"), showlegend=False,
                                 hovertemplate="%{x} Blätter: erwartet %{y:.1f}<extra></extra>"), row=1, col=2)
    fig.update_yaxes(title_text="Bäume", row=1, col=1)
    return _base(fig, height=330)


def build_anhaengen(profil, n):
    """Wahrscheinlichkeit jedes Baums beim Zufallsanhängen (erreichbare zuerst) gegen 1/n^(n-2) beim Prüfer-Würfeln."""
    xs = list(range(1, len(profil) + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=list(profil), mode="lines", line=dict(color=C.COLOR_BAD, width=2, shape="hv"), name="Zufallsanhängen",
                             hovertemplate="Baum %{x}: %{y:.4f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[1, len(profil)], y=[1.0 / len(profil)] * 2, mode="lines", line=dict(color=C.COLOR_MAIN, width=2, dash="dash"), name="Prüfer-Würfeln (gleichverteilt)",
                             hovertemplate="je Baum %{y:.5f}<extra></extra>"))
    fig.update_xaxes(title_text=f"alle {len(profil):,} Bäume bei n = {n} (erreichbare zuerst)".replace(",", "."))
    fig.update_yaxes(title_text="Wahrscheinlichkeit je Baum")
    return _base(fig, height=300)


def build_hoehe(kurve, zeilen):
    """Verhältnis der exakten mittleren Höhe zu √(2πn) über n (logarithmisch) und die Stichproben der Tabelle mit ±2 Standardfehlern."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[r["n"] for r in kurve], y=[r["quotient"] for r in kurve], mode="lines+markers", line=dict(color=C.COLOR_LINE, width=3), name="exakt",
                             hovertemplate="n = %{x}: %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[r["n"] for r in zeilen], y=[r["quotient_stichprobe"] for r in zeilen], mode="markers",
                             error_y=dict(type="data", array=[2 * r["hoehe_se"] / math.sqrt(2 * math.pi * r["n"]) for r in zeilen], visible=True),
                             marker=dict(color=C.COLOR_ACCENT, size=8, symbol="diamond"), name="Stichprobe ± 2 Standardfehler", hovertemplate="n = %{x}: %{y:.3f}<extra></extra>"))
    fig.add_hline(y=1.0, line=dict(color="rgba(120,120,120,0.8)", dash="dot"))
    fig.update_xaxes(title_text="Knoten n", type="log")
    fig.update_yaxes(title_text="mittlere Höhe ÷ √(2πn)", range=[0.4, 1.1])
    return _base(fig, height=330)


def build_chi(tab):
    """p-Werte der Chi-Quadrat-Läufe je Verfahren (ein Punkt je vorab festgelegtem Zufalls-Seed), gestrichelt p = 0,05."""
    verfahren = [v for v in tab["laeufe"] if v != "Zufallsanhängen"]
    fig = go.Figure()
    for i, v in enumerate(verfahren):
        laeufe = tab["laeufe"][v]
        fig.add_trace(go.Scatter(x=[i + (r["seed_nr"] - (len(laeufe) - 1) / 2) * 0.03 for r in laeufe], y=[r["p"] for r in laeufe], mode="markers",
                                 marker=dict(size=9, color=C.COLOR_MAIN, line=dict(color="white", width=1)), name=v, showlegend=False,
                                 hovertemplate=v + ", Seed-Nr. %{customdata}: p = %{y:.3f}<extra></extra>", customdata=[r["seed_nr"] for r in laeufe]))
    fig.add_hline(y=0.05, line=dict(color=C.COLOR_BAD, dash="dash"), annotation_text="p = 0,05", annotation_position="top left")
    fig.update_xaxes(tickmode="array", tickvals=list(range(len(verfahren))), ticktext=verfahren, range=[-0.6, len(verfahren) - 0.4])
    fig.update_yaxes(title_text="p-Wert", range=[0, 1.02])
    return _base(fig, height=300, legend=False)


def build_kosten(zeilen):
    """Zufallszahlen je Baum über n (doppelt logarithmisch): Prüfer, Wilson, Aldous-Broder (Mittel der Tabelle)."""
    fig = go.Figure()
    for v, farbe in (("Prüfer", C.COLOR_MAIN), ("Wilson", C.COLOR_LINE), ("Aldous-Broder", C.COLOR_ACCENT)):
        fig.add_trace(go.Scatter(x=[r["n"] for r in zeilen], y=[r[v]["mittel"] for r in zeilen], mode="lines+markers", line=dict(color=farbe, width=3), name=v,
                                 hovertemplate=v + ", n = %{x}: %{y:.1f}<extra></extra>"))
    fig.update_xaxes(title_text="Knoten n", type="log")
    fig.update_yaxes(title_text="Zufallszahlen je Baum", type="log")
    return _base(fig, height=320)


def build_dekoder(zeilen):
    """Zugriffe auf das Gradfeld über n (doppelt logarithmisch): naiv (Mittel der Zufallscodes) gegen Zeiger."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[r["n"] for r in zeilen], y=[r["naiv_mittel"] for r in zeilen], mode="lines+markers", line=dict(color=C.COLOR_BAD, width=3), name="naiv",
                             hovertemplate="naiv, n = %{x}: %{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[r["n"] for r in zeilen], y=[r["zeiger_mittel"] for r in zeilen], mode="lines+markers", line=dict(color=C.COLOR_MAIN, width=3), name="Zeiger",
                             hovertemplate="Zeiger, n = %{x}: %{y:,.0f}<extra></extra>"))
    fig.update_xaxes(title_text="Knoten n", type="log")
    fig.update_yaxes(title_text="Zugriffe auf das Gradfeld", type="log")
    return _base(fig, height=320)

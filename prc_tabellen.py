"""Eingefrorene Messtabellen: lädt `prc_eingefroren.json` (erzeugt von `tools/prc_make_tables.py`, Messreihe `REIHE_TABELLEN`).

Die Datei enthält nur ganze Zahlen (Summen) und die daraus abgeleiteten exakten Größen; Mittel, Standardfehler und z-Werte entstehen hier aus den Summen,
damit jede Zahl in README und App nachgerechnet werden kann (tests/test_claims.py)."""

import json
from functools import lru_cache
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "prc_eingefroren.json"


@lru_cache(maxsize=1)
def lade():
    return json.loads(DATEI.read_text(encoding="utf-8"))


def zeile(liste, n):
    """Die Zeile mit `n` aus einer Tabellenliste (Höhe, Kosten, Kurve, Dekoder, Aufzählung)."""
    for z in liste:
        if z["n"] == n:
            return z
    raise KeyError(n)

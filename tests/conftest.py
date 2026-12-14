"""Gemeinsame Fixtures: die Mini-Instanz, an der jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b).

Handbeispiel H1 (von Hand gerechnet): n = 6, Kanten 1-3, 2-3, 3-4, 4-5, 4-6. Blätter 1, 2, 5, 6. Kleinstes Blatt 1 -> notiere 3; Blatt 2 -> 3; jetzt ist 3 ein Blatt -> 4;
Blatt 5 -> 4; übrig 4-6. Code (3, 3, 4, 4), Grade 1, 1, 3, 3, 1, 1 (= 1 + Häufigkeit im Code), 4!/(2!·2!) = 6 Bäume zu diesen Graden, |Aut| = 8, also 6!/8 = 90 Codes für diese Form.
Diese Werte sind die Referenz für alle Demos der Linie, die einen Prüfer-Decoder brauchen."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from prc_baum import norm  # noqa: E402

H1_N = 6
H1_KANTEN = norm([(1, 3), (2, 3), (3, 4), (4, 5), (4, 6)])
H1_CODE = (3, 3, 4, 4)
H1_GRADE = [1, 1, 3, 3, 1, 1]


@pytest.fixture
def h1():
    return H1_N, H1_KANTEN, H1_CODE

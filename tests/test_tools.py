"""Die Werkzeuge im Repo: `tools/prc_make_tables.py --check` rechnet die kleinen Zellen der eingefrorenen Datei neu und findet keine Abweichung; Aufbau der Datei."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_rechnet_die_kleinen_zellen_neu_und_findet_nichts():
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONUTF8": "1"}
    res = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "prc_make_tables.py"), "--check"], capture_output=True, text=True, encoding="utf-8", env=env,
                         cwd=ROOT, timeout=170, stdin=subprocess.DEVNULL)
    assert res.returncode == 0, res.stdout + res.stderr
    assert " 0 Fehler" in res.stdout, res.stdout


def test_eingefrorene_datei_hat_die_erwarteten_tabellen_und_raster():
    tab = json.loads((ROOT / "prc_eingefroren.json").read_text(encoding="utf-8"))
    assert set(tab) >= {"meta", "enumeration", "hoehe", "kurve", "kosten", "chi", "dekoder"}
    assert [r["n"] for r in tab["enumeration"]] == list(range(2, 9))
    assert [r["n"] for r in tab["hoehe"]] == [10, 30, 100, 300, 1000, 3000, 10000]
    assert [r["n"] for r in tab["kosten"]] == [8, 40, 100, 300, 1000]
    assert tab["chi"]["n"] == 5 and tab["chi"]["ziehungen"] == 125000 and tab["chi"]["seeds"] == 20
    assert all(len(v) == 20 for v in tab["chi"]["laeufe"].values())
    assert set(tab["chi"]["laeufe"]) == {"Prüfer", "Aldous-Broder", "Wilson", "Zufallsanhängen"}
    for r in tab["enumeration"]:
        assert r["menge_gleich"] and r["baeume"] == r["decoder_verschieden"] == (r["n"] ** (r["n"] - 2) if r["n"] > 2 else 1)
        assert r["hin_zurueck"] == r["codes"] and r["zeiger_min"] == r["zeiger_max"] == 6 * r["n"] - 9

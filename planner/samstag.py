"""
samstag.py — faire Samstags-Rotation (1 Tierarzt + 1 TFA) erzeugen.

    python -m planner.samstag            # zeigt die Rotation ab KW 52/2026
    python -m planner.samstag --schreiben   # schreibt sie in config.py (Block SAMSTAG_FAIR)

Regeln (Abstimmung 15.12.2026):
  - je Samstag ein Arzt aus SA_AERZTE und eine TFA aus SA_TFAS
  - fair: feste Reihenfolge – wer seit Beginn der Rotation (KW 52/2026) am wenigsten
    Samstage hatte, ist dran; bei Gleichstand, wer am längsten keinen hatte
    (dafür zählt die Vergangenheit seit SA_ZAEHLEN_AB). Keine „Nachholrunden“.
  - geschlossene Samstage (Feiertage, PRAXIS_GESCHLOSSEN) werden übersprungen
  - Samstage, die schon von Hand eingetragen sind, bleiben unangetastet (zählen aber mit)
  - wer an dem Samstag Urlaub/Krank hat, wird übersprungen
Ergebnis ist eine FESTE Liste in config.py (vorhersehbar für alle). Ausnahmen trägt
Nicolas wie gewohnt von Hand ein; manuelle Einträge haben Vorrang.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from config import FEIERTAGE_HH_2026, KW_LETZTE
from .einstellungen import LANGZEIT_KRANK, NUR_MANUELL
from .woche import lade_ist_wochen
from .zellen import parse

SA_AERZTE = ["Florian", "Lisa", "Wilke"]   # Ulf und Hanne machen keine Samstage (15.12.2026)
# Molly und Matthias vorerst nicht automatisch (plant Nicolas von Hand)
# Deborah und Pauline machen keine Samstage; Langzeit-Kranke fallen automatisch raus
SA_TFAS = [p for p in ["Imke", "Nadine", "Nicolas", "Nina", "Emilia", "Kristin", "Alyssa"]
           if p not in LANGZEIT_KRANK and p not in NUR_MANUELL]
SA_ZAEHLEN_AB = 27        # nur für „wer hatte zuletzt“: Samstage seit KW 27/2026
SA_START = 52             # ab hier wird neu verteilt (KW 52/2026)

CONFIG = Path(__file__).resolve().parent.parent / "config.py"


def rotation():
    wochen = lade_ist_wochen(range(SA_ZAEHLEN_AB, KW_LETZTE + 1))
    zaehler = {p: 0 for p in SA_AERZTE + SA_TFAS}
    zuletzt = {p: 0 for p in zaehler}
    arzt_neu, tfa_neu = {}, {}

    for kw, w in wochen.items():
        sa = w.dates[5]
        manuell = {p for p, t in w.gesperrt.items() if 5 in t and parse(t[5]).arbeitet}
        geplant = manuell if kw >= SA_START else {
            p for p in w.plan if parse(w.plan[p][5]).arbeitet}
        for p in geplant & zaehler.keys():
            if kw >= SA_START:
                zaehler[p] += 1   # gezählt wird erst ab der neuen Rotation (alle starten bei 0)
            zuletzt[p] = kw
        if kw < SA_START:
            continue
        if sa in FEIERTAGE_HH_2026:
            arzt_neu[kw] = tfa_neu[kw] = None
            continue

        def frei(p):
            z = parse(w.plan.get(p, ["–"] * 6)[5])
            return not z.abwesend and sa not in w.urlaub.get(p, set()) and sa not in w.krank.get(p, set())

        for pool, ziel in ((SA_AERZTE, arzt_neu), (SA_TFAS, tfa_neu)):
            if manuell & set(pool):
                continue          # schon von Hand besetzt
            kandidaten = [p for p in pool if frei(p)]
            if not kandidaten:
                ziel[kw] = None
                continue
            wahl = min(kandidaten, key=lambda p: (zaehler[p], zuletzt[p], pool.index(p)))
            ziel[kw] = wahl
            zaehler[wahl] += 1
            zuletzt[wahl] = kw
    return arzt_neu, tfa_neu, zaehler


def _block(arzt, tfa) -> str:
    def dict_text(d):
        zeilen, teile = [], []
        for kw in sorted(d):
            teile.append(f"{kw}: {d[kw]!r},")
            if len(teile) == 6:
                zeilen.append("    " + " ".join(teile)); teile = []
        if teile:
            zeilen.append("    " + " ".join(teile))
        return "\n".join(zeilen)
    return (
        "# >>> SAMSTAG_FAIR (erzeugt mit `python -m planner.samstag --schreiben`, nicht von Hand ändern)\n"
        "# Faire Rotation ab KW 52/2026 (intern 54 = KW 1/2027). None = geschlossen/niemand.\n"
        f"SA_ARZT.update({{\n{dict_text(arzt)}\n}})\n"
        f"SA_TFA.update({{\n{dict_text(tfa)}\n}})\n"
        "# <<< SAMSTAG_FAIR\n"
    )


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--schreiben", action="store_true")
    a = ap.parse_args(argv)
    arzt, tfa, zaehler = rotation()
    from config import kw_anzeige
    for kw in sorted(arzt):
        nr, jahr = kw_anzeige(kw)
        print(f"KW {nr:>2}/{jahr}  Arzt: {arzt[kw] or '—':<8} TFA: {tfa.get(kw) or '—'}")
    print("Samstage in der neuen Rotation:", dict(sorted(zaehler.items(), key=lambda x: -x[1])))
    if a.schreiben:
        text = CONFIG.read_text(encoding="utf-8")
        block = _block(arzt, tfa)
        if "# >>> SAMSTAG_FAIR" in text:
            text = re.sub(r"# >>> SAMSTAG_FAIR.*?# <<< SAMSTAG_FAIR\n", block, text, flags=re.S)
        else:
            text = text.replace("\n# ---------------------------------------------------------------------------\n# ECVO",
                                "\n" + block + "\n# ---------------------------------------------------------------------------\n# ECVO", 1)
        CONFIG.write_text(text, encoding="utf-8")
        print("config.py aktualisiert")


if __name__ == "__main__":
    main()

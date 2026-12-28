"""
planer.py — Planer-Schnittstelle.

Ein Planer bekommt eine Woche (mit gesperrten Zellen) und liefert einen
vollständigen Plan {person: [6 Werte]}. Gesperrte Zellen MÜSSEN unverändert
bleiben — `vorschlag()` erzwingt das zusätzlich.

Planer registrieren sich in PLANER, damit Prüfstand und App per Name wählen:
    python -m planner.pruefstand --planer baseline
"""

from __future__ import annotations

from config import ALL_PERSONS
from .woche import Woche, basis_plan
from .zellen import parse


class Planer:
    name = "?"
    beschreibung = ""

    def plane(self, w: Woche) -> dict[str, list[str]]:
        raise NotImplementedError


class BaselinePlaner(Planer):
    """Der bisherige scheduler.py — Messlatte, die der neue Planer schlagen muss."""
    name = "baseline"
    beschreibung = "alter scheduler.py (Wenn-dann-Kette)"

    def plane(self, w: Woche):
        return basis_plan(w.kw)


PLANER: dict[str, Planer] = {p.name: p for p in (BaselinePlaner(),)}
STANDARD = "baseline"   # wird unten auf "loeser" gesetzt


def ist_leer(wert) -> bool:
    """Leere Zelle ("–", "-", "") ohne Notiz. Nur solche Zellen darf ein
    Vorschlag füllen."""
    z = parse(wert)
    return z.leer and not z.notiz.strip()


def _mit_vorlage(w: Woche) -> Woche:
    """Leere Zellen, die der Löser nicht selbst plant (Ärzte, Hanne, Samstage …),
    aus der Vorlage des alten Schedulers vorbelegen. Volle Zellen bleiben."""
    if not w.vorlage:
        return w
    from .regeln import PLANBAR
    plan = {p: list(w.plan.get(p, ["–"] * 6)) for p in ALL_PERSONS}
    for p in ALL_PERSONS:
        v = w.vorlage.get(p)
        if not v:
            continue
        for di in range(6):
            if ist_leer(plan[p][di]) and (p not in PLANBAR or di == 5):
                plan[p][di] = v[di]
    return w.kopie_mit(plan)


def vorschlag(w: Woche, planer: str | None = None) -> dict:
    """Vorschlag berechnen – NUR für leere Zellen.

    Alles, was schon im Plan steht (manuell eingetragen, eingefrorener alter
    Plan, Urlaub/Krank/Feiertag), bleibt unverändert und wird nie überschrieben.

    Rückgabe:
        plan        kompletter Vorschlagsplan
        aenderungen [{person, di, alt, neu}]  nur Zellen, die gefüllt würden
    """
    w2 = _mit_vorlage(w)
    roh = PLANER[planer or STANDARD].plane(w2)
    plan = {p: list(roh.get(p, w2.plan.get(p, ["–"] * 6))) for p in ALL_PERSONS}
    from .einstellungen import NUR_MANUELL
    for p in ALL_PERSONS:
        for di in range(6):
            if p in NUR_MANUELL or not ist_leer(w.plan[p][di]) or di in w.gesperrt.get(p, {}):
                plan[p][di] = w.plan[p][di]
    aenderungen = [
        {"person": p, "di": di, "alt": w.plan[p][di], "neu": plan[p][di]}
        for p in ALL_PERSONS for di in range(6)
        if plan[p][di] != w.plan[p][di]
    ]
    return {"plan": plan, "aenderungen": aenderungen}


def feste_zellen(w: Woche) -> set[tuple[str, int]]:
    """Zellen, die ein Planer nie ändern darf: alles, was nicht leer ist
    (manuelle Einträge, eingefrorener Plan, Urlaub/Krank/Feiertag)."""
    fest = {(p, di) for p, tage in w.gesperrt.items() for di in tage}
    for p in ALL_PERSONS:
        row = w.plan.get(p, ["–"] * 6)
        for di in range(6):
            if not ist_leer(row[di]):
                fest.add((p, di))
    return fest


def nur_eingaben(w: Woche, personen) -> Woche:
    """Für den Prüfstand: Was der Planer vorab wissen darf.

    - Abwesenheiten bleiben stehen und gesperrt (echte Eingaben).
    - Ärzte, Empfang usw. bleiben wie geplant (Eingabe für die TFA-Planung).
    - Alle übrigen Zellen der zu planenden `personen` werden geleert, damit
      ein Planer die Lösung nicht einfach aus dem Ist-Plan abschreiben kann.
    """
    eing, plan = {}, {p: list(r) for p, r in w.plan.items()}
    for p, tage in w.gesperrt.items():
        keep = {di: v for di, v in tage.items() if parse(v).abwesend}
        if keep:
            eing[p] = keep
    for p in personen:
        if all(parse(v).leer for v in plan[p][:5]):
            # Person war in der Woche gar nicht eingeplant (z.B. noch nicht
            # eingestellt) → bleibt leer und gesperrt, wird nicht verplant
            eing[p] = {di: plan[p][di] for di in range(6)}
            continue
        for di in range(6):
            if not parse(plan[p][di]).abwesend:
                plan[p][di] = "–"
    return Woche(w.kw, w.dates, plan, eing, w.urlaub, w.krank, w.ulf_historie, w.vorlage)


# Neuer Planer (am Dateiende importiert, um Zirkelbezug zu vermeiden)
from .loeser import LoeserPlaner  # noqa: E402
PLANER[LoeserPlaner.name] = LoeserPlaner()
STANDARD = LoeserPlaner.name

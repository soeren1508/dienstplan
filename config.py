"""
config.py — Alle Konstanten für den Dienstplan Tierarztpraxis Hamburg 2026.
"""

from datetime import date

# ---------------------------------------------------------------------------
# Schultage (di=0=Mo … di=4=Fr)
# Platzhalter – leicht änderbar
# ---------------------------------------------------------------------------
SCHULTAGE = {
    "Alyssa":   [3],   # Do — dauerhaft, Fr ab 15:30 nach der Schule zur Arbeit
    "Pauline":  [2],   # Mi
    "Molly":    [3],   # Do (Platzhalter, ab Ausbildungsbeginn 03.08.)
    "Matthias": [1],   # Di (Platzhalter, ab Ausbildungsbeginn 03.08.)
}

# KWs, in denen kein Schultag stattfindet (Schulferien, Prüfungsblöcke etc.)
# Abgeleitet aus AKTUELL_Dienstplan_07Apr.xlsx
SCHUL_AUSFALL: dict[str, set[int]] = {
    "Pauline": {16, 29, 30, 33, 34, 43, 52}, # Osterferien, Sommerferien, Herbstferien, Weihnachten
    "Alyssa":  {16},                          # Osterferien (KW15: Halbtagsschule+OP)
}

# ---------------------------------------------------------------------------
# Durchlaufende Wochennummer ("KW" intern)
# ---------------------------------------------------------------------------
# Intern zählt die App die Wochen ab KW 1/2026 einfach weiter:
#   1–53  = KW 1–53 / 2026   (2026 hat 53 ISO-Wochen, KW 53 = 28.12.–03.01.)
#   54–105 = KW 1–52 / 2027  (interne Nr. 54 = KW 1/2027 usw.)
# So bleiben alle gespeicherten Einträge (overrides.json "45" usw.) gültig, und
# Wechsel-Rhythmen (gerade/ungerade Woche) laufen über den Jahreswechsel
# ohne Sprung weiter. Angezeigt wird immer die echte ISO-KW + Jahr.
WOCHE1_MONTAG = date(2025, 12, 29)      # Montag der KW 1/2026
KW_ERSTE, KW_LETZTE = 17, 105           # planbar: KW 17/2026 … KW 52/2027


def kw_montag(kw: int) -> date:
    from datetime import timedelta
    return WOCHE1_MONTAG + timedelta(weeks=kw - 1)


def kw_aus_datum(d: date) -> int:
    return (d - WOCHE1_MONTAG).days // 7 + 1


def kw_anzeige(kw: int) -> tuple[int, int]:
    """(ISO-KW, Jahr) für die Anzeige, z.B. 54 → (1, 2027)."""
    iso = kw_montag(kw).isocalendar()
    return iso[1], iso[0]


# ---------------------------------------------------------------------------
# Feiertage Hamburg 2026 + 2027
# ---------------------------------------------------------------------------
FEIERTAGE_HH_2026: set[date] = {
    date(2026, 4, 6),   # Ostermontag      → KW15 Mo
    date(2026, 5, 1),   # Tag der Arbeit   → KW18 Fr
    date(2026, 5, 14),  # Christi Himmelfahrt → KW20 Do
    date(2026, 5, 25),  # Pfingstmontag    → KW22 Mo
    date(2026, 10, 3),  # Tag d. Dt. Einheit → KW40 Sa
    date(2026, 12, 25), # 1. Weihnachtstag → KW52 Fr
    date(2026, 12, 26), # 2. Weihnachtstag → KW52 Sa
    # ── 2027 ──
    date(2027, 1, 1),   # Neujahr           → KW53/2026 Fr
    date(2027, 3, 26),  # Karfreitag
    date(2027, 3, 29),  # Ostermontag
    date(2027, 5, 1),   # Tag der Arbeit (Sa)
    date(2027, 5, 6),   # Christi Himmelfahrt
    date(2027, 5, 17),  # Pfingstmontag
    date(2027, 10, 3),  # Tag d. Dt. Einheit (So)
    date(2027, 10, 31), # Reformationstag (So)
    date(2027, 12, 25), # 1. Weihnachtstag (Sa)
    date(2027, 12, 26), # 2. Weihnachtstag (So)
}

# ---------------------------------------------------------------------------
# Arzt-Basismuster (wenn anwesend, kein Urlaub/Feiertag)
# Index: 0=Mo, 1=Di, 2=Mi, 3=Do, 4=Fr, 5=Sa
# Sa = "–" als Platzhalter, wird von Sa-Rotation überschrieben
# ---------------------------------------------------------------------------
ARZT_PATTERNS = {
    "Ulf":     ["09:00–17:00", "09:00–17:00", "09:00–17:00", "–", "–",        "–"],
    "Wilke":   ["FD (09–16)",  "SD (12–19)",  "FD OP",       "SD (12–19)", "FD OP",       "–"],
    "Florian": ["SD (13–19)",  "FD (09–14)",  "SD (12–19)",  "FD (09–16)", "FD (09–16)",  "–"],
    "Lisa":    ["OP Ganztag",  "FD (09–16)",  "09–12 Uhr",   "OP Ganztag", "SD (12–19)",  "–"],
}

# Hanne (Tierärztin): festes Wochenmuster ab KW 51/2026, solange kein manueller
# Eintrag vorliegt (manuelle Overrides haben Vorrang). Freitags immer frei.
# Schreibweise wie bei Nicolas: "SD (11–19)" / "FD (09–17)".
HANNE_START  = date(2026, 12, 14)
HANNE_MUSTER = ["SD (11–19)", "FD (09–17)", "SD (11–19)", "FD (09–17)", "–", "–"]

# ---------------------------------------------------------------------------
# Personalzeitlinie
# ---------------------------------------------------------------------------
# Alyssa bleibt dauerhaft (kein Austritt mehr ab KW26) — arbeitet fortlaufend
# mit Do-Schule + Fr ab 15:30.
PERSONAL_EXIT: dict[str, int] = {}

PERSONAL_ENTRY = {
    # Ausbildungsbeginn 03.08.2026 = KW32
    "Molly":    {"kw_start": 32, "mode": "tandem"},
    "Matthias": {"kw_start": 32, "mode": "tandem"},
}

# Nina: befristetes Default-Muster für Juli, solange kein manueller Eintrag
# vorliegt (Di–Do 08:30–17:00, Fr 15:00–19:00). Manuelle Overrides haben
# immer Vorrang. Ab August wird das Muster überarbeitet.
NINA_JULI_KWS = [28, 29, 30, 31]
NINA_JULI_MUSTER_DI_DO = "08:30–17:00 Uhr"
NINA_JULI_MUSTER_FR    = "15:00–19:00 Uhr"

# ---------------------------------------------------------------------------
# Urlaub-Korrekturen (Person, kw, di) — Tage die in der Urlaubsplanung fehlen
# ---------------------------------------------------------------------------
VACATION_OVERRIDES: list[tuple] = [
    ("Alyssa",  23, 5),   # KW23 Sa
    ("Florian", 24, 5),   # KW24 Sa
    ("Kristin", 25, 5),   # KW25 Sa
    ("Nicolas", 27, 5),   # KW27 Sa
    ("Imke",    28, 5),   # KW28 Sa
    ("Nicolas", 28, 5),   # KW28 Sa
    ("Wilke",   30, 5),   # KW30 Sa
    ("Deborah", 30, 5),   # KW30 Sa
    ("Pauline", 31, 5),   # KW31 Sa
    ("Nadine",  34, 5),   # KW34 Sa
    ("Imke",    37, 5),   # KW37 Sa
    ("Kristin", 21, 4),   # KW21 Fr: fehlt in Urlaubsdatei, Ref zeigt Urlaub
]

# ---------------------------------------------------------------------------
# Prüfungstage (Person, kw, di)  — di=0..4
# ---------------------------------------------------------------------------
PRUEFUNGSTAGE: list[tuple] = [
    ("Alyssa", 23, 1),
    ("Alyssa", 23, 2),
]

# ---------------------------------------------------------------------------
# Notdienste (aus Referenz-Excel, nicht aus Prompt-Config)
# Format: (Arzt, TFA, kw, di)
# Abgeleitet aus AKTUELL_Dienstplan_07Apr.xlsx:
#   KW36 Mi (02.09.): Florian + Kristin
#   KW49 Do (03.12.): Wilke + Imke
# ---------------------------------------------------------------------------
NOTDIENSTE: list[tuple] = [
    ("Florian", "Kristin", 36, 2),   # KW36 Mi
    ("Wilke",   "Imke",    49, 3),   # KW49 Do
]

# ---------------------------------------------------------------------------
# Samstags-Arzt-Rotation (direkt aus Excel abgeleitet – Ground Truth)
# None = Feiertag oder kein Dienst
# ---------------------------------------------------------------------------
SA_ARZT: dict[int, str | None] = {
    15: "Wilke",   16: "Lisa",    17: "Florian", 18: "Florian",
    19: "Wilke",   20: "Lisa",    21: "Florian", 22: "Wilke",
    23: "Lisa",    24: "Lisa",    25: "Wilke",   26: "Florian",
    27: "Lisa",    28: "Wilke",   29: "Florian", 30: "Lisa",
    31: "Wilke",   32: "Florian", 33: "Lisa",    34: "Wilke",
    35: "Florian", 36: "Lisa",    37: "Wilke",   38: "Florian",
    39: "Wilke",   40: None,
    41: "Florian", 42: "Lisa",    43: "Wilke",   44: "Florian",
    45: "Lisa",    46: "Wilke",   47: "Florian", 48: "Lisa",
    49: "Wilke",   50: "Florian", 51: "Lisa",    52: None,
}

# Samstags-TFA-Rotation (direkt aus Excel abgeleitet – Ground Truth)
# None = keine TFA (Urlaub-Engpass oder Sommer)
SA_TFA: dict[int, str | None] = {
    15: "Imke",    16: "Nadine",  17: "Kristin", 18: "Alyssa",
    19: "Kristin", 20: "Imke",    21: "Nicolas", 22: "Nicolas",
    23: "Kristin", 24: "Imke",    25: "Alyssa",  26: None,
    27: "Nadine",  28: None,      29: "Nicolas", 30: None,
    31: "Kristin", 32: "Imke",    33: "Nadine",  34: "Nicolas",
    35: None,      36: None,      37: "Kristin", 38: "Nadine",
    39: "Imke",    40: None,
    41: "Nicolas", 42: None,      43: None,      44: "Kristin",
    45: "Imke",    46: "Nadine",  47: "Nicolas", 48: None,
    49: None,      50: "Kristin", 51: "Imke",    52: None,
}

# ---------------------------------------------------------------------------
# ECVO Congress (Florian)
# ---------------------------------------------------------------------------
ECVO_TAGE: list[tuple] = [
    ("Florian", 22, 2),   # KW22 Mi
    ("Florian", 22, 3),   # KW22 Do
    ("Florian", 22, 4),   # KW22 Fr
]

# ---------------------------------------------------------------------------
# Spezial-Assignments
# ---------------------------------------------------------------------------
SPEZIAL: list[tuple] = [
    # (Person, kw, di, wert)
    ("Florian", 52, 3, "FD (09–16)"),   # Heiligabend 24.12. KW52 Do → Florian Dienst
    ("Ulf",     15, 3, "09:00–17:00"),  # KW15 Do → Ulf arbeitet (abweichend vom Basismuster)
]

# ---------------------------------------------------------------------------
# Urlaubsplanung 2026: Nachname → Vorname-Mapping (für parse_vacations)
# ---------------------------------------------------------------------------
NACHNAME_ZU_VORNAME: dict[str, str] = {
    "Krohn":      "Ulf",
    "Gädeken":    "Wilke",
    "Jäger":      "Lisa",
    "Grosser":    "Florian",
    "Bünger":     "Nicolas",
    "Herzog":     "Kristin",
    "Wildenhain": "Deborah",
    "Leonhard":   "Imke",
    "Engel":      "Nadine",
    "Andic":      "Alyssa",
    "Bormann":    "Pauline",
    # Neue Mitarbeiter 2026
    "Schrodt":    "Molly",
    "Sternbach":  "Matthias",
    "Jaß":        "Nina",
}

# ---------------------------------------------------------------------------
# Vollständige Personenliste (Planungs-Reihenfolge)
# ---------------------------------------------------------------------------
ALL_PERSONS = [
    "Ulf", "Wilke", "Florian", "Lisa",
    "Hanne",                    # Ärztin (manuell, noch nicht in Auto-Rotation)
    "Kristin", "Deborah", "Imke", "Nadine", "Nicolas",
    "Alyssa", "Pauline",
    # Neue Mitarbeiter — nur manuell planbar
    "Molly", "Matthias",        # Azubis (Ausbildungsbeginn 03.08. = KW32)
    "Nina",                     # TFA (manuell + Juli-Default, noch nicht in Auto-Rotation)
    "Emilia",                   # TFA (neu ab Nov 2026, vorerst nur manuell durch Nicolas)
]
ARZTE        = ["Ulf", "Wilke", "Florian", "Lisa"]
ARZTE_MANUAL = ["Hanne"]       # Ärzte in UI-Gruppe, aber nicht auto-scheduliert
# ACHTUNG: TFAS treibt die automatische Planung (scheduler.py) -- Pauline
# bleibt hier drin, damit sich an ihrer Auto-Verplanung nichts ändert.
TFAS         = ["Kristin", "Deborah", "Imke", "Nadine", "Nicolas", "Alyssa", "Pauline"]
TFAS_MANUAL  = ["Nina", "Emilia"]  # TFAs in UI-Gruppe, aber nicht auto-scheduliert
AZUBIS       = ["Molly", "Matthias"]
# Rein optische Umgruppierung: Pauline wird weiterhin ganz normal wie eine
# TFA automatisch verplant (siehe TFAS oben), erscheint im UI aber unter
# "Azubis" statt "TFAs". Siehe app.py (tfas/azubis-Aufbau für die API).
TFAS_DISPLAY_ALS_AZUBI = ["Pauline"]
AUSHILFEN: list[str] = []      # Ronja ausgeschieden
EMPFANG: list[str] = []       # Nicolette ausgeschieden (Nov 2026)


# ---------------------------------------------------------------------------
# Tage-Mapping
# ---------------------------------------------------------------------------
DAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa"]

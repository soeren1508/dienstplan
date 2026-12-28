# Dienstplan 2026/2027 – Tierarztpraxis Hamburg

Flask-PWA zur Dienstplanung (FD/SD, Urlaub, Krank, Überstunden). Deployt auf Render (Free, Frankfurt).

## Aufbau
- `app.py` – Flask-API, Auth (`EDIT_PIN` als Render-Env-Var), Auto-Save nach GitHub
- `scheduler.py` – `generate_week(kw, vacations, auffl, krank=None)`, automatische Planung
- `config.py` – Personen, Gruppen, Muster, Feiertage, Rotationen
- `vacations.py` – liest `Urlaubsplanung 2026.xlsx` ("U" = Urlaub, "K" = Krank)
- `rules.py` – alte Regelprüfung; live genutzt wird `_validate_plan()` in `app.py`
- `templates/index.html` – komplette Oberfläche (HTML+CSS+JS in einer Datei)
- `static/sw.js` – Service Worker, cached nur statische Dateien, nie HTML/API

## Wochennummern (seit Dez 2026: 2026 + 2027)
- Intern zählt `kw` durchlaufend ab KW 1/2026: 1–53 = 2026 (2026 hat KW 53), 54 = KW 1/2027 … 105 = KW 52/2027.
  Helfer in `config.py`: `kw_montag()`, `kw_aus_datum()`, `kw_anzeige()`; im Frontend `kwAusDatum()`, `kwIso()`, `kwText()`.
- `overrides.json`-Schlüssel sind diese internen Nummern ("54" = KW 1/2027). Alte Einträge unverändert gültig.
- Gerade/ungerade (Deborah, Schul-Rhythmus, Emilia) läuft durchlaufend weiter → nach KW 53/2026 kippt die
  Zuordnung zur ISO-KW (KW 1/2027 = intern 54 = „gerade“).
- Für 2027 fehlen noch: Urlaubsplanung 2027 (Excel), Schulferien 2027.
- Samstage ab KW 1/2027: faire feste Rotation (Block SAMSTAG_FAIR in config.py, erzeugt mit
  `python -m planner.samstag --schreiben`; nach Personaländerung neu erzeugen). Geschlossene Tage: `PRAXIS_GESCHLOSSEN`.
- Sono bei Ulf: faire Rotation im Planer (`ulf_historie`, alle außer Pauline).

## Grundplan: eingefroren / leer (seit 28.12.2026, Wunsch des Nutzers)
- Wochen bis intern 56 (KW 3/2027) sind eingefroren: `plan_fest.json` = Grundplan, wie er am 28.12. angezeigt
  wurde. Diese Wochen werden NIE mehr neu berechnet (nur neu eingetragener/gestrichener Urlaub/Krank wirkt).
- Spätere Wochen sind leer, nur Urlaub/Krank/Feiertag/Geschlossen. Der alte Scheduler läuft nur noch als
  „Vorlage“ (`_vorlage_cache`) für den 🤖-Vorschlag.
- 🤖 füllt NUR leere Zellen (`ist_leer()` in planner/planer.py); Übernehmen prüft das serverseitig nochmal.
- Startet der Server, ohne den Stand von GitHub laden zu können, wird Speichern mit 503 verweigert
  (`_SYNC_OK`), sonst würde ein veralteter Stand neuere Einträge überschreiben. Beim Beenden werden
  ausstehende Pushes noch abgeschlossen (`_flush_pushes`, atexit).
- „Reset“ (Woche löschen) und „Neu“ wurden entfernt, `/api/overrides/clear` antwortet 410.
- Ursache des Vorfalls: Grundplan wurde bei jedem Neustart/Urlaubsänderung neu gerechnet (Kaskade über alle
  Folgewochen), und parallele GitHub-Pushes konnten sich gegenseitig verlieren (jetzt: Warteschlange pro Datei,
  immer neuester Stand, Wiederholung bei Fehler).

## Daten und Persistenz
- `overrides.json`, `vacation_overrides.json`, `overtime_rotation.json`, `dismissed_issues.json`
  werden von der App per GitHub-Contents-API auf `main` committet (Env: `GITHUB_TOKEN`).
- Auto-Save-Commits tragen `[skip render] [skip ci]`. `[skip deploy]` kennt Render NICHT.
- Manuelle Overrides haben immer Vorrang vor der Auto-Planung und dürfen nie überschrieben werden.
- Vor `git push` immer `git pull --rebase origin main` (die App committet laufend).

## Personen (Stand Okt 2026)
- Ärzte: Ulf, Wilke, Florian, Lisa (auto); Hanne (festes Muster ab 14.12.2026: Mo+Mi SD 11–19, Di+Do FD 09–17,
  Fr frei – `HANNE_MUSTER` in config.py); Schnellauswahl hat „Assistenz Hanne“
- TFAs: Deborah, Imke, Nadine, Nicolas (auto); Kristin (nur manuell durch Nicolas, Roboter lässt sie leer – `NUR_MANUELL`); Alyssa (langzeitkrank); Nina (manuell, Juli-Muster); Emilia (neu Nov 2026; frei abwechselnd: gerade KW Di, ungerade KW Fr)
- Azubis (Anzeige): Molly, Matthias, Pauline (Pauline wird intern wie TFA geplant, `TFAS_DISPLAY_ALS_AZUBI`)
- Nicolette (Empfang) ist seit Nov 2026 ausgeschieden und entfernt; Ronja ebenso.

## Bedienung / Wünsche des Nutzers
- Zelle antippen: Schnellauswahl mit FD ▾ / SD ▾ (aufklappbar), Mitteldienst, Urlaub, Krank, „📆 Zeitraum…“.
- Abwesenheit (Krank/Urlaub/Frei/WB) auch für Zeiträume (Von/Bis, Schnellwahl Woche/2 Wochen).
- Regelprobleme sind ausgeblendet: `SHOW_RULE_ISSUES = false` in `index.html`.
- 🔄-Button lädt die neueste Version (löscht Service Worker und Caches).

## Mobil (iPhone) – gelernte Stolpersteine
- Kopfzeile mit Tagen ist eine eigene, per JS horizontal synchronisierte Tabelle (`#frozen-head-wrap`)
  außerhalb von `.table-wrap`, weil `overflow-x:auto` sonst `position:sticky` am Seitenrand verhindert.
- Die echte `<thead>` in `#table-wrap` ist mit `visibility: collapse` versteckt (liefert Spaltenbreiten).
- Kein `transform` auf `.topbar` – `.topbar-actions` (fixed) würde sonst an der Kopfzeile kleben.
- Nach Änderungen an `index.html` lokal den Flask-Server komplett neu starten (Template-Cache).
- Schärfe: kein `transform`/`filter` mit Bruchteil-Pixeln auf Text (Kopfzeile wird per `scrollLeft`
  synchronisiert, Hover-Effekte nur bei `@media (hover: hover)`), Systemschrift `-apple-system`.
- Mobil: genau 3 Tage pro Bildschirmbreite (`--daycol`), Wischen rastet tageweise ein (scroll-snap).
- Erste Spalte der eingefrorenen Kopfzeile braucht `z-index: 20` (Tages-Zellen haben 10).
- Ansicht-Modus: beim Öffnen springt die Tabelle so, dass direkt nach den Namen der heutige Tag
  beginnt (`positioniereHeute()`, einmal pro Wochenwechsel). Heute = nur blauer Rahmen, kein Hintergrund.

## Farben (Stand 06.11.2026, vom Nutzer so gewünscht)
- EINE klare Farbe pro Dienst, für Ärzte, TFAs und Azubis gleich:
  Frühdienst klares Blau (#8ec5ff), Spätdienst klares Orange (#ffb870), ganztags Grün.
  Anmeldung hat dieselbe Dienstfarbe, nur fett.
- Azubis mit „Schule ab 15:30“ / „Schule 15:30 bei …“ (Schule + danach Dienst) = Spätdienst-Farbe;
  nur „Schule“ ohne Uhrzeit ist grau.
- Keine Farben pro Arzt und keine Seitenbalken (vom Nutzer abgelehnt: zu unruhig).
- Abwesend gedämpft grau, Krank rosa mit roter Schrift. Logik: `cellClass()`/`schichtVon()` in index.html.

## Deployment
- Render-Dienst „dienstplan“, Auto-Deploy „On Commit“ muss aktiv sein (Settings → Build & Deploy).
- Bei Deploy-Fehlern zuerst https://status.render.com prüfen.
- Crewmeister-Anbindung wurde geprüft und verworfen (API nur lesend, Modul nicht gebucht).

## Planungs-Agent (neu, in Arbeit)
- Übergabe-Dokument: `docs/planer.md` – zuerst lesen, nicht den ganzen Code.
- Regelwerk-Entwurf mit offenen Fragen: `docs/regeln.md`; Muster der echten Wochen: `docs/analyse.md` (generiert).
- Code in `planner/`, Oberfläche in `static/vorschlag.js` (index.html dafür nicht lesen).
- Vorschläge nur sichtbar mit Env `VORSCHLAG_AKTIV=1` (live an). Füllt nur leere Zellen.

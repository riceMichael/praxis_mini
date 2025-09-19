# Praxis Mini (CLI)

Kleine Praxis-Verwaltung als Kommandozeilen-Tool. Enthält:
- **Patienten**, **Termine**, **Rechnungen**
- **Validierung** (E-Mail, doppelte IDs, negative Beträge, fehlende Patienten)
- **Persistenz** via **JSON** (Datei per `--db` wählbar, Standard: `praxis.json`)
- **Bericht** über offene Gesamtsumme
- **Unit-Tests** (pytest)

## Stack
- Python 3.11
- Standardbibliothek: `argparse`, `dataclasses`, `json`, `re`, `datetime`
- Tests: `pytest`

## Voraussetzungen
- Python 3.11.x installiert
- (Optional) Git für Versionierung

## Setup
```bash
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q                     # erwartet: 5 passed
Schnellstart (Beispiel mit eigener DB-Datei demo.json)
bash
Code kopieren
# Patient anlegen
python app.py --db demo.json add-patient --id 1 --name "Max Mustermann" --birthdate 1990-05-01 --email max@example.com

# Termin anlegen
python app.py --db demo.json add-appointment --id 500 --patient 1 --date 2025-10-10 --reason "Erstvorstellung"

# Rechnungen anlegen
python app.py --db demo.json add-invoice --id 100 --patient 1 --amount 79.90
python app.py --db demo.json add-invoice --id 101 --patient 1 --amount 20

# Anzeigen
python app.py --db demo.json list-patients
python app.py --db demo.json list-appointments
python app.py --db demo.json list-invoices --only-open
python app.py --db demo.json report-outstanding

# Rechnung bezahlen
python app.py --db demo.json pay-invoice --id 100
python app.py --db demo.json report-outstanding
CLI-Überblick
--db <datei>: Pfad zur JSON-Datenbank (Standard: praxis.json)

--no-save: führt Befehle aus, speichert aber nicht (nur Lesen/Simulation)

Subcommands:

add-patient --id ID --name NAME --birthdate YYYY-MM-DD --email EMAIL [--phone "+49 ..."]

list-patients

add-appointment --id ID --patient PATIENT_ID --date YYYY-MM-DD --reason TEXT

list-appointments

add-invoice --id ID --patient PATIENT_ID --amount BETRAG

list-invoices [--only-open]

pay-invoice --id RECHNUNG_ID

report-outstanding

Datenhaltung
Alle Daten werden als JSON gespeichert (lesbar/portabel).

Struktur wird über models.py (Dataclasses) serialisiert/deserialisiert.

Projektstruktur
bash
Code kopieren
praxis_mini/
├─ app.py          # CLI & Persistenz (Laden/Speichern von JSON)
├─ models.py       # Domänenmodelle, Validierung, Repository, (De-)Serialisierung
├─ tests/
│  └─ test_basic.py
├─ requirements.txt
└─ README.md
Tests
bash
Code kopieren
pytest -q
Erwartet: 5 passed.

Design-Notizen
Datumsformat: YYYY-MM-DD

Validierungen in __post_init__ (E-Mail-Format, Zukunftsdatum, Betrag ≥ 0, Name nicht leer)

Repository kapselt Operationen; JSON über to_dict() / from_dict()

CLI mit argparse und Subcommands (s.o.)

Ideen für Erweiterungen
Auto-ID-Vergabe

Suche/Filter (z. B. search-patients --name "Muster")

CSV-Import/Export

Doppelbuchungs-Check bei Terminen

Kleine REST-API oder TUI (Text UI)
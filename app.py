import argparse, json, os
from models import Repository, Patient, Appointment, Invoice, parse_date

# Wird in main() initialisiert
repo: Repository

def cmd_add_patient(args):
    p = Patient(id=args.id, name=args.name, birthdate=parse_date(args.birthdate), email=args.email, phone=args.phone)
    repo.add_patient(p)
    print(f"Patient {p.id} angelegt: {p.name}")

def cmd_list_patients(args):
    patients = repo.list_patients()
    if not patients:
        print("Keine Patienten vorhanden.")
        return
    for p in patients:
        phone = f" | {p.phone}" if getattr(p, "phone", None) else ""
        print(f"#{p.id} | {p.name} | {p.birthdate} | {p.email}{phone}")

def cmd_add_appointment(args):
    a = Appointment(id=args.id, patient_id=args.patient, date=parse_date(args.date), reason=args.reason)
    repo.add_appointment(a)
    print(f"Termin {a.id} für Patient {a.patient_id} angelegt am {a.date} – {a.reason}")

def cmd_list_appointments(args):
    appts = repo.list_appointments(patient_id=args.patient)
    if not appts:
        print("Keine Termine gefunden.")
        return
    for a in appts:
        print(f"#{a.id} | Patient {a.patient_id} | {a.date} | {a.reason}")

def cmd_add_invoice(args):
    inv = Invoice(id=args.id, patient_id=args.patient, amount=float(args.amount))
    repo.add_invoice(inv)
    print(f"Rechnung {inv.id} für Patient {inv.patient_id} angelegt: {inv.amount:.2f} €")

def cmd_list_invoices(args):
    invs = repo.list_invoices(only_open=args.only_open)
    if not invs:
        print("Keine Rechnungen gefunden.")
        return
    for i in invs:
        status = "offen" if not i.paid else "bezahlt"
        print(f"#{i.id} | Patient {i.patient_id} | {i.amount:.2f} € | {status}")

def cmd_pay_invoice(args):
    repo.pay_invoice(args.id)
    print(f"Rechnung {args.id} als bezahlt markiert.")

def cmd_report_outstanding(args):
    print(f"Offene Summe: {repo.outstanding_total():.2f} €")

def build_parser():
    parser = argparse.ArgumentParser(description="Praxis Mini CLI")
    parser.add_argument("--db", default="praxis.json", help="Pfad zur JSON-DB (Standard: praxis.json)")
    parser.add_argument("--no-save", action="store_true", help="Nicht automatisch speichern (nur lesen)")
    sub = parser.add_subparsers(required=True)

    p_add = sub.add_parser("add-patient", help="Patient anlegen")
    p_add.add_argument("--id", type=int, required=True)
    p_add.add_argument("--name", type=str, required=True)
    p_add.add_argument("--birthdate", type=str, required=True, help="YYYY-MM-DD")
    p_add.add_argument("--email", type=str, required=True)
    p_add.add_argument("--phone", type=str, help="Telefonnummer (optional)")
    p_add.set_defaults(func=cmd_add_patient)

    p_list = sub.add_parser("list-patients", help="Patienten anzeigen")
    p_list.set_defaults(func=cmd_list_patients)

    a_add = sub.add_parser("add-appointment", help="Termin anlegen")
    a_add.add_argument("--id", type=int, required=True)
    a_add.add_argument("--patient", type=int, required=True)
    a_add.add_argument("--date", type=str, required=True, help="YYYY-MM-DD")
    a_add.add_argument("--reason", type=str, required=True)
    a_add.set_defaults(func=cmd_add_appointment)

    a_list = sub.add_parser("list-appointments", help="Termine anzeigen")
    a_list.add_argument("--patient", type=int, required=False)
    a_list.set_defaults(func=cmd_list_appointments)

    i_add = sub.add_parser("add-invoice", help="Rechnung anlegen")
    i_add.add_argument("--id", type=int, required=True)
    i_add.add_argument("--patient", type=int, required=True)
    i_add.add_argument("--amount", type=float, required=True)
    i_add.set_defaults(func=cmd_add_invoice)

    i_list = sub.add_parser("list-invoices", help="Rechnungen anzeigen")
    i_list.add_argument("--only-open", action="store_true")
    i_list.set_defaults(func=cmd_list_invoices)

    i_pay = sub.add_parser("pay-invoice", help="Rechnung bezahlen")
    i_pay.add_argument("--id", type=int, required=True)
    i_pay.set_defaults(func=cmd_pay_invoice)

    rep = sub.add_parser("report-outstanding", help="Summe offener Rechnungen")
    rep.set_defaults(func=cmd_report_outstanding)

    return parser

def load_repo(db_path: str) -> Repository:
    if os.path.exists(db_path):
        with open(db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Repository.from_dict(data)
    return Repository()

def save_repo(db_path: str, repo: Repository) -> None:
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(repo.to_dict(), f, ensure_ascii=False, indent=2)

def main():
    global repo
    parser = build_parser()
    args = parser.parse_args()

    # Laden
    repo = load_repo(args.db)

    # Aktion
    args.func(args)

    # Speichern (sofern nicht unterdrückt)
    if not args.no_save:
        save_repo(args.db, repo)

if __name__ == "__main__":
    main()

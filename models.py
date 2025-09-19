from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, List, Optional
import re

# TLD >= 2 Buchstaben
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

def _normalize_email(s: str) -> str:
    return s.strip().lower()

def _valid_email(s: str) -> bool:
    return isinstance(s, str) and _EMAIL_RE.fullmatch(_normalize_email(s)) is not None

# -------------------------
# Domain-Objekte
# -------------------------
@dataclass
class Patient:
    id: int
    name: str
    birthdate: date
    email: str
    phone: Optional[str] = None

    def __post_init__(self):
        # Datums- und E-Mail-Normalisierung
        if isinstance(self.birthdate, str):
            self.birthdate = date.fromisoformat(self.birthdate)
        self.email = _normalize_email(self.email)

        # Name trimmen und prüfen
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Name darf nicht leer sein")

        # Basis-Validierungen
        if self.id <= 0:
            raise ValueError("Patienten-ID muss > 0 sein")
        if self.birthdate > date.today():
            raise ValueError("Geburtsdatum darf nicht in der Zukunft liegen")
        if not _valid_email(self.email):
            raise ValueError("Ungültige E-Mail-Adresse")

        # Optionale Telefon-Validierung
        if self.phone is not None:
            if not re.fullmatch(r"[0-9+() \-]{5,20}", self.phone):
                raise ValueError("Ungültige Telefonnummer")

@dataclass
class Appointment:
    id: int
    patient_id: int
    date: date
    reason: str

    def __post_init__(self):
        if isinstance(self.date, str):
            self.date = date.fromisoformat(self.date)
        if not self.reason.strip():
            raise ValueError("Grund darf nicht leer sein")

@dataclass
class Invoice:
    id: int
    patient_id: int
    amount: float
    paid: bool = False

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Betrag darf nicht negativ sein")

# -------------------------
# Repository
# -------------------------
class Repository:
    def __init__(self):
        self.patients: Dict[int, Patient] = {}
        self.appointments: Dict[int, Appointment] = {}
        self.invoices: Dict[int, Invoice] = {}

    # ---- Patienten ----
    def add_patient(self, p: Patient) -> None:
        if p.id in self.patients:
            raise ValueError(f"Patienten-ID {p.id} existiert bereits")
        new_email = _normalize_email(p.email)
        for existing in self.patients.values():
            if _normalize_email(existing.email) == new_email:
                raise ValueError("E-Mail ist bereits vergeben")
        self.patients[p.id] = p

    def get_patient(self, pid: int) -> Optional[Patient]:
        return self.patients.get(pid)

    def list_patients(self) -> List[Patient]:
        return list(self.patients.values())

    # ---- Termine ----
    def add_appointment(self, appt: Appointment) -> None:
        if appt.id in self.appointments:
            raise ValueError(f"Termin-ID {appt.id} existiert bereits")
        if appt.patient_id not in self.patients:
            raise ValueError(f"Patient {appt.patient_id} existiert nicht")
        self.appointments[appt.id] = appt

    def list_appointments(self, patient_id: Optional[int] = None) -> List[Appointment]:
        items = self.appointments.values()
        if patient_id is None:
            return list(items)
        return [a for a in items if a.patient_id == patient_id]

    # ---- Rechnungen ----
    def add_invoice(self, inv: Invoice) -> None:
        if inv.id in self.invoices:
            raise ValueError(f"Rechnungs-ID {inv.id} existiert bereits")
        if inv.patient_id not in self.patients:
            raise ValueError(f"Patient {inv.patient_id} existiert nicht")
        self.invoices[inv.id] = inv

    def pay_invoice(self, invoice_id: int) -> None:
        if invoice_id not in self.invoices:
            raise KeyError(f"Rechnung {invoice_id} nicht gefunden")
        inv = self.invoices[invoice_id]
        if not inv.paid:
            self.invoices[invoice_id] = Invoice(
                id=inv.id, patient_id=inv.patient_id, amount=inv.amount, paid=True
            )

    def list_invoices(self, only_open: bool = False) -> List[Invoice]:
        items = list(self.invoices.values())
        return [i for i in items if not i.paid] if only_open else items

    def outstanding_total(self) -> float:
        return round(sum(i.amount for i in self.invoices.values() if not i.paid), 2)

    # Alias für ältere Aufrufe
    def total_outstanding(self) -> float:
        return self.outstanding_total()

    # -------- JSON-Serialisierung --------
    def to_dict(self) -> Dict:
        return {
            "patients": [
                {
                    "id": p.id,
                    "name": p.name,
                    "birthdate": p.birthdate.isoformat(),
                    "email": p.email,
                    "phone": p.phone,
                }
                for p in self.patients.values()
            ],
            "appointments": [
                {
                    "id": a.id,
                    "patient_id": a.patient_id,
                    "date": a.date.isoformat(),
                    "reason": a.reason,
                }
                for a in self.appointments.values()
            ],
            "invoices": [
                {
                    "id": i.id,
                    "patient_id": i.patient_id,
                    "amount": i.amount,
                    "paid": i.paid,
                }
                for i in self.invoices.values()
            ],
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Repository":
        repo = cls()
        for p in data.get("patients", []):
            repo.add_patient(
                Patient(
                    id=int(p["id"]),
                    name=p["name"],
                    birthdate=parse_date(p["birthdate"]),
                    email=p["email"],
                    phone=p.get("phone"),
                )
            )
        for a in data.get("appointments", []):
            repo.add_appointment(
                Appointment(
                    id=int(a["id"]),
                    patient_id=int(a["patient_id"]),
                    date=parse_date(a["date"]),
                    reason=a["reason"],
                )
            )
        for i in data.get("invoices", []):
            repo.add_invoice(
                Invoice(
                    id=int(i["id"]),
                    patient_id=int(i["patient_id"]),
                    amount=float(i["amount"]),
                    paid=bool(i.get("paid", False)),
                )
            )
        return repo

def parse_date(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()

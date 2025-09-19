import pytest
from datetime import date
from models import Repository, Patient, Appointment, Invoice

def test_add_patient_and_validate_email():
    repo = Repository()
    p = Patient(id=1, name="Max", birthdate=date(1990,5,1), email="max@example.com")
    repo.add_patient(p)
    assert repo.get_patient(1).name == "Max"
    with pytest.raises(ValueError):
        Patient(id=2, name=" ", birthdate=date(1990,5,1), email="x@x.de")
    with pytest.raises(ValueError):
        Patient(id=3, name="Anna", birthdate=date(1990,5,1), email="keine.mail")

def test_appointments_require_existing_patient():
    repo = Repository()
    p = Patient(id=1, name="Max", birthdate=date(1990,5,1), email="max@example.com")
    repo.add_patient(p)
    a = Appointment(id=10, patient_id=1, date=date(2025,1,1), reason="Checkup")
    repo.add_appointment(a)
    assert len(repo.list_appointments()) == 1
    with pytest.raises(ValueError):
        repo.add_appointment(Appointment(id=11, patient_id=999, date=date(2025,1,2), reason="X"))

def test_invoices_and_outstanding_total():
    repo = Repository()
    p = Patient(id=1, name="Max", birthdate=date(1990,5,1), email="max@example.com")
    repo.add_patient(p)
    repo.add_invoice(Invoice(id=100, patient_id=1, amount=50.0))
    repo.add_invoice(Invoice(id=101, patient_id=1, amount=20.0))
    assert repo.outstanding_total() == 70.0
    repo.pay_invoice(100)
    assert repo.outstanding_total() == 20.0

def test_phone_valid():
    p = Patient(id=1, name="A", birthdate=date(1990,1,1), email="a@x.de", phone="+49 89 123456")
    r = Repository()
    r.add_patient(p)  # sollte ohne Fehler funktionieren
    assert r.patients[1].phone.startswith("+49")

def test_phone_invalid():
    with pytest.raises(ValueError):
        Patient(id=1, name="A", birthdate=date(1990,1,1), email="a@x.de", phone="ab!!")

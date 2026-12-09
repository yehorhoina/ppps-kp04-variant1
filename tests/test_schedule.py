"""Unit-тести для модуля «Запис до лікаря» (Варіант 1)."""

from datetime import date, datetime

import pytest

from clinic.models import Doctor, Patient
from clinic.schedule import (
    AppointmentNotFoundError,
    Schedule,
    SlotOverlapError,
)


@pytest.fixture
def sample_doctor() -> Doctor:
    return Doctor(name="Коваль О. В.", specialty="Терапевт")


@pytest.fixture
def sample_patients() -> tuple[Patient, Patient]:
    return (
        Patient(full_name="Іваненко Петро", phone="+380671112233"),
        Patient(full_name="Петренко Марія", phone="+380504445566"),
    )


def test_book_appointment_success(sample_doctor: Doctor, sample_patients: tuple[Patient, Patient]) -> None:
    """Юз-кейс 1: успішний запис пацієнта до лікаря на вільний час."""
    schedule = Schedule()
    p1, _ = sample_patients
    start_time = datetime(2026, 12, 10, 9, 0)

    appointment = schedule.book(sample_doctor, p1, start_time)

    assert appointment.appointment_id == 1
    assert appointment.doctor == sample_doctor
    assert appointment.patient == p1
    assert appointment.start == start_time
    assert appointment.end == datetime(2026, 12, 10, 9, 30)


def test_get_doctor_day_schedule_filters_and_sorts(
    sample_doctor: Doctor, sample_patients: tuple[Patient, Patient]
) -> None:
    """Юз-кейс 2: перегляд записів лікаря на день (фільтрація за лікарем, датою та сортування)."""
    schedule = Schedule()
    other_doctor = Doctor(name="Мельник І. С.", specialty="Хірург")
    p1, p2 = sample_patients

    schedule.book(sample_doctor, p2, datetime(2026, 12, 10, 11, 0))
    schedule.book(sample_doctor, p1, datetime(2026, 12, 10, 9, 0))
    schedule.book(sample_doctor, p1, datetime(2026, 12, 11, 9, 0))
    schedule.book(other_doctor, p2, datetime(2026, 12, 10, 10, 0))

    day_list = schedule.get_doctor_day_schedule(sample_doctor, date(2026, 12, 10))

    assert len(day_list) == 2
    assert [app.start for app in day_list] == [
        datetime(2026, 12, 10, 9, 0),
        datetime(2026, 12, 10, 11, 0),
    ]


def test_cancel_appointment_frees_slot(
    sample_doctor: Doctor, sample_patients: tuple[Patient, Patient]
) -> None:
    """Юз-кейс 3: скасування запису видаляє його з розкладу і звільняє час."""
    schedule = Schedule()
    p1, p2 = sample_patients
    slot = datetime(2026, 12, 10, 14, 0)

    app = schedule.book(sample_doctor, p1, slot)
    removed = schedule.cancel(app.appointment_id)

    assert removed == app
    assert schedule.get_doctor_day_schedule(sample_doctor, date(2026, 12, 10)) == []

    # Перевіряємо, що звільнений слот можна зайняти повторно
    rebooked = schedule.book(sample_doctor, p2, slot)
    assert rebooked.patient == p2


def test_overlapping_appointment_raises_error(
    sample_doctor: Doctor, sample_patients: tuple[Patient, Patient]
) -> None:
    """Порушення правила: перетин інтервалу прийому (через 15 хв) викликає SlotOverlapError."""
    schedule = Schedule()
    p1, p2 = sample_patients
    schedule.book(sample_doctor, p1, datetime(2026, 12, 10, 10, 0))

    with pytest.raises(SlotOverlapError):
        schedule.book(sample_doctor, p2, datetime(2026, 12, 10, 10, 15))


def test_boundary_exact_30_minutes_gap_is_allowed(
    sample_doctor: Doctor, sample_patients: tuple[Patient, Patient]
) -> None:
    """Граничне значення: запис рівно через 30 хвилин (10:30 після 10:00) не є перетином."""
    schedule = Schedule()
    p1, p2 = sample_patients
    first = schedule.book(sample_doctor, p1, datetime(2026, 12, 10, 10, 0))
    second = schedule.book(sample_doctor, p2, datetime(2026, 12, 10, 10, 30))

    assert first.end == second.start
    assert len(schedule.get_doctor_day_schedule(sample_doctor, date(2026, 12, 10))) == 2


def test_cancel_nonexistent_appointment_raises_error() -> None:
    """Додаткова перевірка: спроба скасувати неіснуючий запис викликає AppointmentNotFoundError."""
    schedule = Schedule()
    with pytest.raises(AppointmentNotFoundError):
        schedule.cancel(999)

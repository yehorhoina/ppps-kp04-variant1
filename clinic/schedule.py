"""Бізнес-логіка розкладу та правила запису до лікаря."""

from __future__ import annotations

from datetime import date, datetime

from clinic.models import Appointment, Doctor, Patient


class BookingError(Exception):
    """Базовий виняток порушення правил запису на прийом."""


class SlotOverlapError(BookingError):
    """Виняток при перетині нового запису з існуючим записом лікаря."""


class AppointmentNotFoundError(BookingError):
    """Виняток при спробі скасувати неіснуючий запис."""


class Schedule:
    """Розклад прийомів лікарів клініки."""

    SLOT_DURATION_MINUTES: int = 30

    def __init__(self) -> None:
        self._appointments: list[Appointment] = []
        self._next_id: int = 1

    def book(self, doctor: Doctor, patient: Patient, start: datetime) -> Appointment:
        """Юз-кейс 1: Записати пацієнта до лікаря на заданий час."""
        if start.tzinfo is not None:
            raise BookingError("Час запису має бути переданий без часового поясу (naive datetime).")

        for existing in self._appointments:
            if existing.doctor == doctor and existing.overlaps_with(start, self.SLOT_DURATION_MINUTES):
                raise SlotOverlapError(
                    f"Лікар {doctor.name} вже має запис з {existing.start:%H:%M} до {existing.end:%H:%M}."
                )

        appointment = Appointment(
            appointment_id=self._next_id,
            doctor=doctor,
            patient=patient,
            start=start,
            duration_minutes=self.SLOT_DURATION_MINUTES,
        )
        self._appointments.append(appointment)
        self._next_id += 1
        return appointment

    def get_doctor_day_schedule(self, doctor: Doctor, day: date) -> list[Appointment]:
        """Юз-кейс 2: Переглянути записи лікаря на задану дату."""
        day_appointments = [
            app
            for app in self._appointments
            if app.doctor == doctor and app.start.date() == day
        ]
        return sorted(day_appointments, key=lambda app: app.start)

    def cancel(self, appointment_id: int) -> Appointment:
        """Юз-кейс 3: Скасувати запис за його ідентифікатором."""
        for index, app in enumerate(self._appointments):
            if app.appointment_id == appointment_id:
                return self._appointments.pop(index)
        raise AppointmentNotFoundError(f"Запис із ID={appointment_id} не знайдено.")

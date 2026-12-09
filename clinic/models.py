"""Доменні моделі модуля «Запис до лікаря»."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Doctor:
    """Сутність лікаря."""

    name: str
    specialty: str


@dataclass(frozen=True)
class Patient:
    """Сутність пацієнта."""

    full_name: str
    phone: str


@dataclass(frozen=True)
class Appointment:
    """Запис пацієнта на прийом до лікаря (стандартна тривалість 30 хвилин)."""

    appointment_id: int
    doctor: Doctor
    patient: Patient
    start: datetime
    duration_minutes: int = 30

    @property
    def end(self) -> datetime:
        """Повертає дату і час завершення прийому."""
        return self.start + timedelta(minutes=self.duration_minutes)

    def overlaps_with(self, other_start: datetime, other_duration_minutes: int = 30) -> bool:
        """Перевіряє, чи перетинається поточний інтервал прийому із заданим."""
        other_end = other_start + timedelta(minutes=other_duration_minutes)
        return self.start < other_end and other_start < self.end

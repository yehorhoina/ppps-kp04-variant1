"""Модуль запису пацієнтів до лікаря (Варіант 1)."""

from clinic.models import Appointment, Doctor, Patient
from clinic.schedule import (
    AppointmentNotFoundError,
    BookingError,
    Schedule,
    SlotOverlapError,
)

__all__ = [
    "Appointment",
    "Doctor",
    "Patient",
    "Schedule",
    "BookingError",
    "SlotOverlapError",
    "AppointmentNotFoundError",
]

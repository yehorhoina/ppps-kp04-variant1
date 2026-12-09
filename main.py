"""Демонстраційний сценарій роботи модуля «Запис до лікаря»."""

from datetime import date, datetime

from clinic.models import Doctor, Patient
from clinic.schedule import BookingError, Schedule


def main() -> None:
    schedule = Schedule()
    doctor = Doctor(name="Коваль Олена Вікторівна", specialty="Терапевт")
    patient_1 = Patient(full_name="Іваненко Петро", phone="+380671112233")
    patient_2 = Patient(full_name="Петренко Марія", phone="+380504445566")
    patient_3 = Patient(full_name="Сидоренко Андрій", phone="+380937778899")

    target_day = date(2026, 12, 10)

    print("=== 1. Запис пацієнтів до лікаря ===")
    app1 = schedule.book(doctor, patient_1, datetime(2026, 12, 10, 10, 0))
    print(f"Створено запис #{app1.appointment_id}: {app1.patient.full_name}, {app1.start:%H:%M}-{app1.end:%H:%M}")

    app2 = schedule.book(doctor, patient_2, datetime(2026, 12, 10, 10, 30))
    print(f"Створено запис #{app2.appointment_id}: {app2.patient.full_name}, {app2.start:%H:%M}-{app2.end:%H:%M}")

    print("\n=== Демонстрація порушення правила (перетин часу прийому) ===")
    try:
        schedule.book(doctor, patient_3, datetime(2026, 12, 10, 10, 15))
    except BookingError as err:
        print(f"Очікувана відмова при записі на 10:15: {err}")

    print(f"\n=== 2. Розклад лікаря ({doctor.name}) на {target_day.isoformat()} ===")
    for item in schedule.get_doctor_day_schedule(doctor, target_day):
        print(f"  #{item.appointment_id} | {item.start:%H:%M} - {item.end:%H:%M} | {item.patient.full_name} ({item.patient.phone})")

    print(f"\n=== 3. Скасування запису #{app1.appointment_id} ===")
    cancelled = schedule.cancel(app1.appointment_id)
    print(f"Скасовано запис #{cancelled.appointment_id} ({cancelled.patient.full_name} на {cancelled.start:%H:%M})")

    print(f"\nОновлений розклад на {target_day.isoformat()}:")
    for item in schedule.get_doctor_day_schedule(doctor, target_day):
        print(f"  #{item.appointment_id} | {item.start:%H:%M} - {item.end:%H:%M} | {item.patient.full_name}")


if __name__ == "__main__":
    main()

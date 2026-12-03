
import re

from django.db import transaction, IntegrityError
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .models import Patient, Appointment


def validate_phone(phone):

    phone = phone.strip()

    if not re.fullmatch(r"\+?[0-9]{10,15}", phone):
        raise ValueError("Enter a valid phone number.")

    return phone


def validate_appointment_date(value):

    appointment_date = parse_datetime(value)

    if appointment_date is None:
        raise ValueError(
            "Use ISO format, for example 2026-12-04T10:00:00+05:30"
        )

    if timezone.is_naive(appointment_date):
        raise ValueError(
            "Appointment date must include a timezone."
        )

    if appointment_date <= timezone.now():
        raise ValueError("Appointment must be in the future.")

    return appointment_date


def check_availability(appointment_date):

    try:
        date = validate_appointment_date(appointment_date)

        booked = Appointment.objects.filter(
            appointment_date=date,
            status="BOOKED"
        ).exists()

        return {
            "available": not booked,
            "message": (
                "Slot is already booked."
                if booked else
                "Slot is available."
            )
        }

    except ValueError as error:

        return {
            "available": False,
            "message": str(error)
        }


def create_appointment(
    name,
    phone,
    appointment_date,
    reason
):

    try:

        name = name.strip()

        if not name:
            raise ValueError("Patient name is required.")

        phone = validate_phone(phone)

        date = validate_appointment_date(appointment_date)

        if not reason.strip():
            reason = "General checkup"

        with transaction.atomic():

            patient, created = Patient.objects.get_or_create(
                phone=phone,
                defaults={
                    "name": name
                }
            )

            if not created and patient.name != name:
                patient.name = name
                patient.save(update_fields=["name"])

            appointment = Appointment.objects.create(
                patient=patient,
                appointment_date=date,
                reason=reason,
                status="BOOKED"
            )

            return {
                "success": True,
                "appointment_id": appointment.id,
                "patient_name": patient.name,
                "appointment_date": date.isoformat(),
                "message": "Appointment booked successfully."
            }

    except IntegrityError:

        return {
            "success": False,
            "message": "This time slot is already booked."
        }

    except ValueError as error:

        return {
            "success": False,
            "message": str(error)
        }


def cancel_appointment(appointment_id):

    appointment = Appointment.objects.filter(
        id=appointment_id,
        status="BOOKED"
    ).first()

    if appointment is None:
        return {
            "success": False,
            "message": "Active appointment not found."
        }

    appointment.status = "CANCELLED"

    appointment.save(update_fields=["status"])

    return {
        "success": True,
        "message": "Appointment cancelled successfully."
    }

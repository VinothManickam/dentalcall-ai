
import uuid

from django.db import models
from django.db.models import Q


class Patient(models.Model):

    name = models.CharField(max_length=100)

    phone = models.CharField(
        max_length=15,
        unique=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


class Appointment(models.Model):

    STATUS_CHOICES = [
        ("BOOKED", "Booked"),
        ("CANCELLED", "Cancelled"),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="appointments"
    )

    appointment_date = models.DateTimeField()

    reason = models.CharField(
        max_length=200,
        default="General checkup"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="BOOKED"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["appointment_date"],
                condition=Q(status="BOOKED"),
                name="unique_active_appointment_slot"
            )
        ]

        ordering = ["appointment_date"]

    def __str__(self):
        return f"{self.patient.name} - {self.appointment_date}"


class ChatSession(models.Model):

    session_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    previous_response_id = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    messages = models.JSONField(
        default=list,
        blank=True
    )

    pending_booking = models.JSONField(
        default=dict,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return str(self.session_id)

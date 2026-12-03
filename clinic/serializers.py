
from rest_framework import serializers

from .models import Patient, Appointment


class PatientSerializer(serializers.ModelSerializer):

    class Meta:
        model = Patient
        fields = ["id", "name", "phone", "created_at"]
        read_only_fields = ["id", "created_at"]


class AppointmentSerializer(serializers.ModelSerializer):

    patient_name = serializers.CharField(
        source="patient.name",
        read_only=True
    )

    patient_phone = serializers.CharField(
        source="patient.phone",
        read_only=True
    )

    class Meta:
        model = Appointment

        fields = [
            "id",
            "patient",
            "patient_name",
            "patient_phone",
            "appointment_date",
            "reason",
            "status",
            "created_at",
        ]

        read_only_fields = ["id", "created_at"]

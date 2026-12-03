
from django.contrib import admin

from .models import Patient, Appointment, ChatSession


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "phone",
        "created_at"
    ]

    search_fields = [
        "name",
        "phone"
    ]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "patient",
        "appointment_date",
        "reason",
        "status"
    ]

    list_filter = [
        "status",
        "appointment_date"
    ]

    search_fields = [
        "patient__name",
        "patient__phone"
    ]


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):

    list_display = [
        "session_id",
        "created_at",
        "updated_at"
    ]

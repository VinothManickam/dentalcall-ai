
from django.urls import path

from . import views


urlpatterns = [

    path(
        "chat/",
        views.chat_with_ai,
        name="chat"
    ),

    path(
        "appointments/",
        views.view_appointments,
        name="appointments"
    ),

    path(
        "appointments/add/",
        views.add_appointment,
        name="add-appointment"
    ),

    path(
        "appointments/<int:appointment_id>/",
        views.view_appointment,
        name="view-appointment"
    ),

    path(
        "appointments/<int:appointment_id>/cancel/",
        views.cancel_booking,
        name="cancel-appointment"
    ),

    path(
        "patients/",
        views.view_patients,
        name="patients"
    ),

]

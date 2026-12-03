import logging

logger = logging.getLogger(__name__)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from django.shortcuts import get_object_or_404

from .models import Patient, Appointment, ChatSession

from .serializers import (
    PatientSerializer,
    AppointmentSerializer
)

from .ai_agent import run_agent

from .services import (
    create_appointment,
    cancel_appointment
)


# 1. AI CHAT API



@api_view(["POST"])
def chat_with_ai(request):

    message = request.data.get("message")
    session_id = request.data.get("session_id")

    if not isinstance(message, str) or not message.strip():
        return Response(
            {"error": "Message is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if session_id:
        session = get_object_or_404(
            ChatSession,
            session_id=session_id
        )
    else:
        session = ChatSession.objects.create()

    try:
        result = run_agent(
            message=message.strip(),
            session=session
        )

        return Response({
            "session_id": str(session.session_id),
            "reply": result["reply"]
        })

    except Exception:
        logger.exception("DentalCall Groq AI error")

        return Response(
            {
                "error": (
                    "AI service unavailable. "
                    "Check the Django terminal for details."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )



# 2. VIEW ALL APPOINTMENTS

@api_view(["GET"])
def view_appointments(request):

    appointments = Appointment.objects.select_related(
        "patient"
    ).all()

    serializer = AppointmentSerializer(
        appointments,
        many=True
    )

    return Response(serializer.data)


# 3. CREATE APPOINTMENT MANUALLY

@api_view(["POST"])
def add_appointment(request):

    data = request.data

    required_fields = [
        "name",
        "phone",
        "appointment_date",
        "reason"
    ]

    for field in required_fields:

        if not data.get(field):

            return Response(
                {"error": f"{field} is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

    result = create_appointment(
        name=data["name"],
        phone=data["phone"],
        appointment_date=data["appointment_date"],
        reason=data["reason"]
    )

    if not result["success"]:

        return Response(
            result,
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        result,
        status=status.HTTP_201_CREATED
    )


# 4. VIEW SINGLE APPOINTMENT

@api_view(["GET"])
def view_appointment(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    serializer = AppointmentSerializer(appointment)

    return Response(serializer.data)


# 5. CANCEL APPOINTMENT

@api_view(["PATCH"])
def cancel_booking(request, appointment_id):

    result = cancel_appointment(appointment_id)

    if not result["success"]:

        return Response(
            result,
            status=status.HTTP_404_NOT_FOUND
        )

    return Response(result)


# 6. VIEW ALL PATIENTS

@api_view(["GET"])
def view_patients(request):

    patients = Patient.objects.all().order_by("-created_at")

    serializer = PatientSerializer(
        patients,
        many=True
    )

    return Response(serializer.data)

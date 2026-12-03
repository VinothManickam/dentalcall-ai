
import json
import os
import re
from groq import Groq

from .services import check_availability, create_appointment


api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=api_key)

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


SYSTEM_PROMPT = """
You are DentalCall AI, a friendly dental clinic receptionist.

Your job is to help patients book dental appointments.

Follow this workflow:
1. Greet the patient.
2. Collect their name.
3. Collect their phone number.
4. Ask the reason for their visit.
5. Ask their preferred appointment date and time.
6. Only after collecting all four details, call check_availability.
7. If available, show the appointment details and ask the patient to confirm.
8. The backend will create the appointment after the patient confirms.
9. Never say an appointment is booked unless the backend confirms success.

Rules:
- Never invent available slots.
- Never book without explicit patient confirmation.
- Never claim booking success if the database operation fails.
- Use ISO 8601 dates with timezone.
- Clinic timezone is Asia/Kolkata (+05:30).
- Clarify ambiguous dates.
- Do not diagnose or prescribe medication.
- For emergencies, advise immediate professional medical attention.
- Keep replies friendly and short.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": (
                "Check availability after collecting the patient's "
                "name, phone, visit reason, and preferred appointment date."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Patient's full name"
                    },
                    "phone": {
                        "type": "string",
                        "description": "Patient's contact phone number"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for the dental visit"
                    },
                    "appointment_date": {
                        "type": "string",
                        "description": (
                            "ISO 8601 date and time with timezone, "
                            "for example 2026-12-04T10:00:00+05:30"
                        )
                    }
                },
                "required": [
                    "name",
                    "phone",
                    "reason",
                    "appointment_date"
                ],
                "additionalProperties": False
            }
        }
    }
]


def is_explicit_confirmation(message):
    normalized = re.sub(
        r"[^\w\s]",
        "",
        message.lower()
    ).strip()

    accepted = {
        "yes",
        "yes please",
        "confirm",
        "confirm booking",
        "i confirm",
        "i confirm the appointment",
        "book it",
        "please book it",
        "go ahead and book",
        "proceed with booking",
        "yes confirm it",
        "okay book it",
        "ok book it",
        "yes book my appointment",
        "yes confirm my appointment"
    }

    return normalized in accepted



def execute_tool(name, arguments, session, latest_message=None):

    # 1. Check appointment availability
    if name == "check_availability":

        required = [
            "name",
            "phone",
            "reason",
            "appointment_date"
        ]

        if not all(
            isinstance(arguments.get(key), str)
            and arguments[key].strip()
            for key in required
        ):
            return {
                "success": False,
                "message": "All patient and appointment details are required."
            }

        booking = {
            "name": arguments["name"].strip(),
            "phone": arguments["phone"].strip(),
            "reason": arguments["reason"].strip(),
            "appointment_date": arguments["appointment_date"].strip()
        }

        result = check_availability(
            booking["appointment_date"]
        )

        if result.get("available"):
            session.pending_booking = booking
        else:
            session.pending_booking = {}

        session.save(update_fields=["pending_booking"])

        return result

    # 2. Book appointment after explicit confirmation
    elif name == "book_appointment":

        if not latest_message or not is_explicit_confirmation(latest_message):
            return {
                "success": False,
                "message": "Explicit patient confirmation is required."
            }

        pending = session.pending_booking or {}

        required = [
            "name",
            "phone",
            "reason",
            "appointment_date"
        ]

        if not all(pending.get(key) for key in required):
            return {
                "success": False,
                "message": "Patient details or appointment slot are missing."
            }

        # Check availability again before booking
        availability = check_availability(
            pending["appointment_date"]
        )

        if not availability.get("available"):
            return {
                "success": False,
                "message": "Sorry, this appointment slot is no longer available."
            }

        # Save appointment in database
        result = create_appointment(
            name=pending["name"],
            phone=pending["phone"],
            reason=pending["reason"],
            appointment_date=pending["appointment_date"]
        )

        if result.get("success"):
            session.pending_booking = {}
            session.save(update_fields=["pending_booking"])

        return result

    return {
        "success": False,
        "message": "Unknown tool: " + str(name)
    }


def complete_booking(session):
    pending = session.pending_booking or {}

    required = ["name", "phone", "reason", "appointment_date"]

    if not all(pending.get(key) for key in required):
        return {
            "success": False,
            "reply": (
                "I don't have all your appointment details yet. "
                "Let's collect them again."
            )
        }

    # Recheck availability immediately before booking.
    availability = check_availability(pending["appointment_date"])

    if not availability.get("available"):
        session.pending_booking = {}
        session.save(update_fields=["pending_booking"])

        return {
            "success": False,
            "reply": (
                "Sorry, that appointment slot is no longer available. "
                "Please choose another date and time."
            )
        }

    result = create_appointment(
        name=pending["name"],
        phone=pending["phone"],
        reason=pending["reason"],
        appointment_date=pending["appointment_date"]
    )

    if result.get("success"):
        session.pending_booking = {}
        session.save(update_fields=["pending_booking"])

        return {
            "success": True,
            "reply": result.get(
                "message",
                "Your dental appointment has been booked successfully."
            )
        }

    return {
        "success": False,
        "reply": result.get(
            "message",
            "Sorry, I could not book your appointment. Please try again."
        )
    }


def run_agent(message, session):

    history = session.messages or []

    # IMPORTANT:
    # If the patient confirms a pending booking,
    # execute the booking directly in Django.
    if (
        session.pending_booking
        and is_explicit_confirmation(message)
    ):

        result = execute_tool(
            name="book_appointment",
            arguments={},
            session=session,
            latest_message=message
        )

        if result.get("success"):
            reply = (
                "Your dental appointment has been "
                "successfully booked! "
                f"Appointment ID: {result.get('appointment_id')}"
            )
        else:
            reply = (
                "Sorry, your appointment has not been booked. "
                + result.get("message", "Please try again.")
            )

        history.extend([
            {
                "role": "user",
                "content": message
            },
            {
                "role": "assistant",
                "content": reply
            }
        ])

        session.messages = history[-20:]
        session.save(update_fields=["messages"])

        return {
            "reply": reply,
            "session_id": str(session.session_id)
        }

    # Normal AI conversation
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(history[-20:])

    messages.append({
        "role": "user",
        "content": message
    })

    for attempt in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2,
            max_tokens=1000
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        if not assistant_message.tool_calls:

            session.messages = messages[1:][-20:]
            session.save(update_fields=["messages"])

            return {
                "reply": assistant_message.content or "",
                "session_id": str(session.session_id)
            }

        for tool_call in assistant_message.tool_calls:

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                result = execute_tool(
                    tool_call.function.name,
                    arguments,
                    session,
                    message
                )

            except Exception as error:
                print("Tool execution error:", error)

                result = {
                    "success": False,
                    "message": "Unable to execute the requested operation."
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return {
        "reply": "Please try again or contact the clinic receptionist.",
        "session_id": str(session.session_id)
    }

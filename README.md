# DentalCall AI – AI-Powered Dental Clinic Receptionist

DentalCall AI is an AI-powered virtual receptionist designed for dental clinics. It helps patients interact with a clinic, check appointment availability, and book appointments through natural language conversations.

## Project Overview

DentalCall AI automates basic dental clinic reception tasks using an AI agent and a Django backend.

### Key Features

- AI-powered patient conversation
- Patient name and phone number collection
- Appointment availability checking
- Appointment booking with patient confirmation
- Phone number validation
- Duplicate appointment slot prevention
- Patient and appointment management using PostgreSQL
- Timezone-aware appointment scheduling (Asia/Kolkata)

## Tech Stack

**Backend**
- Python
- Django
- Django REST Framework

**AI Integration**
- Groq API
- LLM Function Calling / Tool Calling

**Database**
- PostgreSQL

**Development Tools**
- Git
- GitHub
- Postman
- VS Code

## Project Structure

```text
dentalcall-ai/
│
├── clinic/
│   ├── models.py
│   ├── services.py
│   ├── ai_agent.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
│
├── dentalcall/
│   ├── settings.py
│   ├── urls.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/dentalcall-ai.git
cd dentalcall-ai
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never commit your `.env` file or expose your API key.

### 5. Configure PostgreSQL

Create a PostgreSQL database and configure the database settings in Django's `settings.py`.

### 6. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Start the Development Server

```bash
python manage.py runserver
```

Backend runs at:

```text
http://127.0.0.1:8000/
```

## API Endpoint

### AI Chat

**Method:** POST

```text
http://127.0.0.1:8000/api/chat/
```

Example request:

```json
{
  "message": "I want to book a dental appointment"
}
```

The API returns an AI-generated response and a session ID. Continue the conversation using the session ID returned by the API.

## Appointment Booking Workflow

1. Patient starts a conversation.
2. AI receptionist collects patient details.
3. AI checks appointment availability.
4. Patient reviews the appointment details.
5. AI asks for explicit confirmation.
6. Appointment is saved in PostgreSQL.
7. Patient receives the booking confirmation and appointment ID.

## Future Enhancements

- React.js frontend
- Browser-based voice receptionist
- AI-powered incoming and outgoing phone calls
- Appointment cancellation and rescheduling
- Clinic admin dashboard
- Patient appointment history
- Multi-clinic support

## Project Status

**Backend Development:** Core AI chat and appointment booking workflow implemented and database-tested.

**Frontend and Voice Integration:** Planned.



---

*DentalCall AI – Making dental clinic appointment management smarter with AI.*

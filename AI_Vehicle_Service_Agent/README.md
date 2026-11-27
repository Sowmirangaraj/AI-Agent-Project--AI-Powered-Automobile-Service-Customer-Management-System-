# AI Vehicle Service Appointment & Customer Follow-up Agent (OpenAI edition)

A Flask prototype for an automobile service desk. OpenAI classifies a customer's message, then the Python orchestrator routes it to the relevant specialist logic.

## What this moderate version includes
- Flask dashboard and SQLite demo data.
- OpenAI-powered intent classification using the Responses API and a strict JSON schema.
- Python specialist modules for appointment guidance, availability checks, vehicle status, pickup requests, reminders and follow-ups.
- A simple customer assistant page.
- A standalone OpenAI connection test (`test_openai.py`).

## How the flow works
1. Customer enters a message in the Flask assistant.
2. `IntentClassifier` sends the message to OpenAI and receives structured intent data.
3. `ServiceOrchestrator` selects the matching Python workflow.
4. The specialist logic checks the local demo database or guides the user to the correct form.
5. Flask displays the response.

OpenAI classifies the request; it does not directly confirm workshop bookings or change service records. Those actions remain controlled by the Python application and staff.

## Setup on Windows

1. Install Python 3.10 or newer.
2. Extract this ZIP and open Command Prompt in the `AI_Vehicle_Service_Agent` folder.
3. Create and activate a virtual environment:
   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install packages:
   ```bat
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to a new file named `.env` in the project root.
6. Open `.env` and replace the placeholder with your OpenAI API key:
   ```env
   SECRET_KEY=replace-with-a-random-secret
   OPENAI_API_KEY=your_actual_api_key
   OPENAI_MODEL=gpt-4.1-mini
   ```
   Never share your API key or upload `.env` to GitHub. ChatGPT subscriptions and API billing are separate; API usage may require billing/credits on your OpenAI API account.
7. Test the API connection:
   ```bat
   python test_openai.py
   ```
8. Start Flask:
   ```bat
   python app.py
   ```
9. Open `http://127.0.0.1:5000` in your browser and try the AI Assistant.

If the selected model is unavailable to your API project, change `OPENAI_MODEL` to a model shown as available in your API account.

## Demo prompts
- `Check status for TN 37 AB 1234`
- `I want to book a service appointment`
- `Can you arrange vehicle pickup?`
- `Please create a reminder for a service appointment`
- `Please follow up with customers who have not confirmed`

## Project structure
```text
AI_Vehicle_Service_Agent/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── .env.example
├── README.md
├── test_openai.py
├── agents/
│   ├── intent_classifier.py
│   ├── orchestrator.py
│   └── ... specialist agents
├── services/
│   └── openai_service.py
├── static/css/style.css
├── templates/
└── tests/
```

## Demo limitations and safety
- The database contains sample customer and vehicle records. Do not enter real customer personal information into this demo.
- Availability uses sample opening hours, not actual workshop capacity or dealer software.
- Appointment booking is performed through the existing Flask form and sample database.
- Pickup requests require staff confirmation.
- Reminder and follow-up features prepare guidance only; this project does not send SMS, WhatsApp or email.
- Keep a human service advisor responsible for confirming bookings, pickup times, repair estimates and delivery promises.

## Suggested next upgrades
1. Add authenticated staff/customer roles.
2. Connect approved dealer-management and workshop-capacity APIs.
3. Add human approval before customer-facing messages are sent.
4. Add AutoGen after each specialist agent has clearly defined tools, permissions and tests.

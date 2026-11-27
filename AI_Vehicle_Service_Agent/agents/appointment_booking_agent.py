
import json
import uuid
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BOOKINGS_FILE = PROJECT_ROOT / "data" / "appointments.json"


class AppointmentBookingAgent:

    def __init__(self):
        self.agent_name = "AppointmentBookingAgent"
        self.sessions = {}

    def process(self, request):

        session_id = request.get("session_id", "default")
        message = (request.get("message") or "").strip()

        details = self.sessions.setdefault(session_id, {
            "step": "REGISTRATION"
        })

        # STEP 1: Registration number
        if details["step"] == "REGISTRATION":

            registration = (
                request.get("customer_details", {}).get("registration_no")
                or message
            ).upper().replace(" ", "")

            if not re.fullmatch(
                r"[A-Z]{2}\d{2}[A-Z]{1,2}\d{3,4}",
                registration
            ):
                return self.response(
                    "Please provide a valid vehicle registration number."
                )

            from database import get_db

            db = get_db()

            vehicle = db.execute(
                """
                SELECT * FROM vehicles
                WHERE UPPER(REPLACE(registration_no,' ',''))=?
                """,
                (registration,)
            ).fetchone()

            if not vehicle:
                return self.response(
                    "Vehicle not found in our database. Please verify your registration number."
                )

            details["registration_no"] = registration
            details["vehicle_model"] = vehicle["model"]
            details["step"] = "SERVICE_TYPE"

            return self.response(
                f"Vehicle identified successfully: {vehicle['model']}. "
                "What type of service do you need?"
            )

        # STEP 2: Service type
        if details["step"] == "SERVICE_TYPE":

            if not message:
                return self.response("Please provide your service type.")

            details["service_type"] = message
            details["step"] = "DATE"

            return self.response(
                "Which date would you prefer for your appointment?"
            )

        # STEP 3: Appointment date
        if details["step"] == "DATE":

            if not message:
                return self.response("Please provide your preferred date.")

            details["appointment_date"] = message
            details["step"] = "TIME"

            return self.response(
                "What time would you prefer?"
            )

        # STEP 4: Appointment time
        if details["step"] == "TIME":

            if not message:
                return self.response("Please provide your preferred time.")

            details["appointment_time"] = message
            details["step"] = "CONFIRM"

            return self.response(
                f"Please confirm your appointment:\n"
                f"Registration: {details['registration_no']}\n"
                f"Vehicle: {details['vehicle_model']}\n"
                f"Service: {details['service_type']}\n"
                f"Date: {details['appointment_date']}\n"
                f"Time: {details['appointment_time']}\n"
                "Reply YES to confirm or NO to cancel."
            )

        # STEP 5: Confirmation
        if details["step"] == "CONFIRM":

            if message.upper() == "NO":
                self.sessions.pop(session_id, None)

                return self.response(
                    "Your appointment request has been cancelled."
                )

            if message.upper() != "YES":
                return self.response(
                    "Please reply YES to confirm or NO to cancel."
                )

            booking_id = "APT-" + uuid.uuid4().hex[:8].upper()

            booking = {
                "booking_id": booking_id,
                "registration_no": details["registration_no"],
                "vehicle_model": details["vehicle_model"],
                "service_type": details["service_type"],
                "appointment_date": details["appointment_date"],
                "appointment_time": details["appointment_time"],
                "status": "PENDING_CONFIRMATION"
            }

            BOOKINGS_FILE.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            bookings = []

            if BOOKINGS_FILE.exists():
                with open(BOOKINGS_FILE, "r", encoding="utf-8") as file:
                    bookings = json.load(file)

            bookings.append(booking)

            with open(BOOKINGS_FILE, "w", encoding="utf-8") as file:
                json.dump(bookings, file, indent=4)

            self.sessions.pop(session_id, None)

            return {
                "success": True,
                "agent": self.agent_name,
                "booking": booking,
                "message": (
                    f"Appointment request saved successfully. "
                    f"Reference ID: {booking_id}. "
                    "Your requested slot is pending service-centre confirmation."
                )
            }

    def response(self, message):

        return {
            "success": True,
            "agent": self.agent_name,
            "needs_details": True,
            "message": message
        }

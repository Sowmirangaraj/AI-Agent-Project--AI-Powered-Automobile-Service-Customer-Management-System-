
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BOOKINGS_FILE = PROJECT_ROOT / "data" / "appointments.json"


class AppointmentManagementAgent:

    def __init__(self):
        self.agent_name = "AppointmentManagementAgent"

    def load_bookings(self):

        if not BOOKINGS_FILE.exists():
            return []

        with open(BOOKINGS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def save_bookings(self, bookings):

        with open(BOOKINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(
                bookings,
                file,
                indent=4,
                ensure_ascii=False
            )

    def process(self, request):

        details = request.get("customer_details", request)

        intent = request.get(
            "intent",
            details.get("intent", "UNKNOWN")
        )

        booking_id = details.get("booking_id")

        if not booking_id:
            return {
                "success": False,
                "agent": self.agent_name,
                "needs_details": True,
                "missing_fields": ["booking_id"],
                "message": "Please provide your appointment reference number."
            }

        bookings = self.load_bookings()

        booking = next(
            (
                item for item in bookings
                if item.get("booking_id", "").upper()
                == booking_id.strip().upper()
            ),
            None
        )

        if not booking:
            return {
                "success": False,
                "agent": self.agent_name,
                "message": f"No appointment found for reference {booking_id}."
            }

        # CHECK APPOINTMENT STATUS
        if intent == "CHECK_STATUS":

            return {
                "success": True,
                "agent": self.agent_name,
                "booking": booking,
                "message": (
                    f"Your appointment status is "
                    f"{booking.get('status')}."
                )
            }

        # CANCEL APPOINTMENT
        elif intent == "CANCEL_APPOINTMENT":

            if booking.get("status") == "CANCELLED":
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "message": "This appointment is already cancelled."
                }

            booking["status"] = "CANCELLED"

            self.save_bookings(bookings)

            return {
                "success": True,
                "agent": self.agent_name,
                "booking": booking,
                "message": (
                    f"Appointment {booking_id} has been marked as cancelled."
                )
            }

        # RESCHEDULE APPOINTMENT
        elif intent == "RESCHEDULE_APPOINTMENT":

            new_date = details.get("appointment_date")
            new_time = details.get("appointment_time")

            missing_fields = []

            if not new_date:
                missing_fields.append("appointment_date")

            if not new_time:
                missing_fields.append("appointment_time")

            if missing_fields:
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "needs_details": True,
                    "missing_fields": missing_fields,
                    "message": "Please provide the new appointment date and time."
                }

            if booking.get("status") == "CANCELLED":
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "message": "A cancelled appointment cannot be rescheduled."
                }

            booking["appointment_date"] = new_date
            booking["appointment_time"] = new_time
            booking["status"] = "PENDING_CONFIRMATION"

            self.save_bookings(bookings)

            return {
                "success": True,
                "agent": self.agent_name,
                "booking": booking,
                "message": (
                    f"Your reschedule request has been saved. "
                    f"New requested date: {new_date}, "
                    f"time: {new_time}. "
                    f"The new slot is pending service-centre confirmation."
                )
            }

        return {
            "success": False,
            "agent": self.agent_name,
            "message": "Unsupported appointment management request."
        }

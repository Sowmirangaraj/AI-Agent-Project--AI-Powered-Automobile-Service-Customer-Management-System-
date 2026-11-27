
from datetime import datetime
from database import get_db


class AvailabilityAgent:

    def __init__(self):
        self.agent_name = "AvailabilityAgent"

        # Available service centre appointment timings.
        self.available_slots = [
            "09:00",
            "10:00",
            "11:00",
            "12:00",
            "14:00",
            "15:00",
            "16:00",
            "17:00"
        ]

        # These statuses do not block an appointment slot.
        self.inactive_statuses = {
            "CANCELLED",
            "REJECTED"
        }

    def normalize_time(self, time_value):
        """Convert time into HH:MM format."""

        if not time_value:
            return None

        time_value = str(time_value).strip()

        for time_format in ("%H:%M", "%I:%M %p", "%I:%M%p"):
            try:
                return datetime.strptime(
                    time_value.upper(),
                    time_format
                ).strftime("%H:%M")

            except ValueError:
                continue

        return time_value

    def get_booked_slots(self, appointment_date):
        """Get booked appointment times from SQLite."""

        connection = get_db()
        cursor = connection.cursor()

        cursor.execute("PRAGMA table_info(appointments)")

        columns = {
            row[1] for row in cursor.fetchall()
        }

        # Match the actual database schema.
        required_columns = {
            "service_date",
            "service_time"
        }

        if not required_columns.issubset(columns):
            raise RuntimeError(
                "Appointments table must contain "
                "service_date and service_time columns."
            )

        if "status" in columns:

            cursor.execute(
                """
                SELECT service_time, status
                FROM appointments
                WHERE service_date = ?
                """,
                (appointment_date,)
            )

            rows = cursor.fetchall()

            booked_slots = []

            for row in rows:

                appointment_time = self.normalize_time(
                    row["service_time"]
                )

                status = str(
                    row["status"] or ""
                ).strip().upper()

                if (
                    appointment_time
                    and status not in self.inactive_statuses
                ):
                    booked_slots.append(appointment_time)

        else:

            cursor.execute(
                """
                SELECT service_time
                FROM appointments
                WHERE service_date = ?
                """,
                (appointment_date,)
            )

            rows = cursor.fetchall()

            booked_slots = [
                self.normalize_time(row["service_time"])
                for row in rows
            ]

        return booked_slots

    def check_slot(self, appointment_date, appointment_time):
        """Check whether the requested appointment slot is available."""

        requested_time = self.normalize_time(
            appointment_time
        )

        if requested_time not in self.available_slots:
            return False

        booked_slots = self.get_booked_slots(
            appointment_date
        )

        return requested_time not in booked_slots

    def list_slots(self, appointment_date):
        """Return available appointment slots for a date."""

        booked_slots = self.get_booked_slots(
            appointment_date
        )

        available_slots = [
            slot
            for slot in self.available_slots
            if slot not in booked_slots
        ]

        return available_slots

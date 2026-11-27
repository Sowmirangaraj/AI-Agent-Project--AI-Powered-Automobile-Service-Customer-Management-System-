
"""Follow-up and Reminder Agent for automobile customer service."""

import json
from datetime import date, datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "followups.json"


class FollowupAgent:

    def __init__(self, data_file=None):
        self.data_file = Path(data_file) if data_file else DATA_FILE

    # --------------------------------------------------
    # 1. LOAD JSON DATA
    # --------------------------------------------------

    def load_data(self):

        if not self.data_file.exists():
            return []

        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            return data if isinstance(data, list) else []

        except (json.JSONDecodeError, OSError):
            return []

    # --------------------------------------------------
    # 2. SAVE JSON DATA
    # --------------------------------------------------

    def save_data(self, data):

        self.data_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(self.data_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    # --------------------------------------------------
    # 3. GET VEHICLE FOLLOW-UPS
    # --------------------------------------------------

    def get_followups(self, registration_no):

        data = self.load_data()

        registration_no = (
            str(registration_no).replace(" ", "").strip().upper()
        )

        for vehicle in data:

            stored_registration = (
                str(vehicle.get("registration_no", ""))
                .replace(" ", "")
                .strip()
                .upper()
            )

            if stored_registration == registration_no:
                return vehicle.get("followups", [])

        return None

    # --------------------------------------------------
    # 4. PARSE FOLLOW-UP DATE
    # --------------------------------------------------

    def parse_date(self, date_value):

        if not date_value:
            return None

        formats = [
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S"
        ]

        for date_format in formats:

            try:
                return datetime.strptime(
                    str(date_value),
                    date_format
                ).date()

            except ValueError:
                continue

        return None

    # --------------------------------------------------
    # 5. CATEGORIZE FOLLOW-UPS
    # --------------------------------------------------

    def categorize_followups(self, followups):

        today = date.today()

        pending = []
        completed = []
        overdue = []
        upcoming = []

        for item in followups:

            status = str(
                item.get("status", "")
            ).strip().lower()

            due_date = self.parse_date(
                item.get("followup_date")
                or item.get("due_date")
            )

            if status in ("completed", "closed", "resolved"):

                completed.append(item)

            elif status in ("pending", "open", "in progress"):

                pending.append(item)

                if due_date:

                    if due_date < today:
                        overdue.append(item)

                    elif due_date >= today:
                        upcoming.append(item)

        return {
            "pending": pending,
            "completed": completed,
            "overdue": overdue,
            "upcoming": upcoming
        }

    # --------------------------------------------------
    # 6. DETERMINE CUSTOMER'S REQUESTED FILTER
    # --------------------------------------------------

    def get_requested_filter(self, customer_details):

        message = str(
            customer_details.get("message")
            or customer_details.get("query")
            or customer_details.get("user_message")
            or ""
        ).lower()

        # Explicit filter supplied by classifier or router
        explicit_filter = str(
            customer_details.get("followup_filter")
            or customer_details.get("status_filter")
            or ""
        ).lower().strip()

        valid_filters = {
            "pending",
            "completed",
            "overdue",
            "upcoming",
            "all"
        }

        if explicit_filter in valid_filters:
            return explicit_filter

        # Detect requested category from customer message
        if "overdue" in message:
            return "overdue"

        if "upcoming" in message:
            return "upcoming"

        if "completed" in message:
            return "completed"

        if "pending" in message:
            return "pending"

        return "all"

    # --------------------------------------------------
    # 7. MARK FOLLOW-UP AS COMPLETED
    # --------------------------------------------------

    def complete_followup(self, registration_no, followup_id):

        data = self.load_data()

        registration_no = (
            str(registration_no).replace(" ", "").strip().upper()
        )

        for vehicle in data:

            stored_registration = (
                str(vehicle.get("registration_no", ""))
                .replace(" ", "")
                .strip()
                .upper()
            )

            if stored_registration != registration_no:
                continue

            for item in vehicle.get("followups", []):

                if str(item.get("followup_id")) == str(followup_id):

                    status = str(
                        item.get("status", "")
                    ).strip().lower()

                    if status in (
                        "completed",
                        "closed",
                        "resolved"
                    ):

                        return {
                            "success": True,
                            "message": (
                                "This follow-up is already completed."
                            )
                        }

                    item["status"] = "Completed"

                    item["completed_date"] = (
                        date.today().isoformat()
                    )

                    self.save_data(data)

                    return {
                        "success": True,
                        "message": (
                            f"Follow-up {followup_id} "
                            "has been marked as completed."
                        )
                    }

            return {
                "success": False,
                "message": (
                    "Follow-up ID not found for this vehicle."
                )
            }

        return {
            "success": False,
            "message": (
                "Vehicle registration number not found."
            )
        }

    # --------------------------------------------------
    # 8. FORMAT FOLLOW-UP DETAILS
    # --------------------------------------------------

    def format_followups(self, followups):

        if not followups:
            return "No follow-up requests are available."

        message = "Your vehicle follow-up details:\n"

        for item in followups:

            due_date = (
                item.get("followup_date")
                or item.get("due_date")
                or "N/A"
            )

            message += (
                f"\nFollow-up ID: {item.get('followup_id', 'N/A')}"
                f"\nRequest Type: {item.get('request_type', 'N/A')}"
                f"\nDescription: {item.get('description', 'N/A')}"
                f"\nStatus: {item.get('status', 'N/A')}"
                f"\nAdvisor: {item.get('advisor', 'N/A')}"
                f"\nCreated Date: {item.get('created_date', 'N/A')}"
                f"\nDue Date: {due_date}"
                "\n"
            )

        return message

    # --------------------------------------------------
    # 9. MAIN PROCESS
    # --------------------------------------------------

    def process(self, customer_details):

        if not isinstance(customer_details, dict):

            return {
                "success": False,
                "agent": "FollowupAgent",
                "message": "Invalid request format."
            }

        # Support direct and nested customer details
        details = customer_details.get(
            "customer_details",
            customer_details
        )

        if not isinstance(details, dict):

            return {
                "success": False,
                "agent": "FollowupAgent",
                "message": "Customer details are missing."
            }

        registration_no = (
            details.get("registration_no")
            or customer_details.get("registration_no")
        )

        if not registration_no or not str(registration_no).strip():

            return {
                "success": False,
                "agent": "FollowupAgent",
                "message": (
                    "Please provide your vehicle registration number."
                )
            }

        intent = customer_details.get(
            "intent",
            details.get("intent", "PENDING_FOLLOWUP")
        )

        # ------------------------------------------
        # COMPLETE FOLLOW-UP
        # ------------------------------------------

        if str(intent).upper() == "COMPLETE_FOLLOWUP":

            followup_id = (
                details.get("followup_id")
                or customer_details.get("followup_id")
            )

            if not followup_id:

                return {
                    "success": False,
                    "agent": "FollowupAgent",
                    "message": "Please provide the follow-up ID."
                }

            result = self.complete_followup(
                str(registration_no),
                followup_id
            )

            result["agent"] = "FollowupAgent"

            return result

        # ------------------------------------------
        # RETRIEVE FOLLOW-UPS
        # ------------------------------------------

        followups = self.get_followups(
            str(registration_no)
        )

        if followups is None:

            return {
                "success": False,
                "agent": "FollowupAgent",
                "message": (
                    "No follow-up records found for this vehicle."
                )
            }

        categories = self.categorize_followups(followups)

        # Determine what customer wants to see
        requested_filter = self.get_requested_filter(
            customer_details
        )

        # Filter records before displaying
        if requested_filter == "all":

            filtered_followups = followups

        else:

            filtered_followups = categories[requested_filter]

        # Format only the requested records
        message = self.format_followups(
            filtered_followups
        )

        # Give a more useful message when a category is empty
        if not filtered_followups and requested_filter != "all":

            message = (
                f"No {requested_filter} follow-up requests "
                "are available for this vehicle."
            )

        # Summary
        message += (
            "\n\nFollow-up Summary:"
            f"\nPending: {len(categories['pending'])}"
            f"\nCompleted: {len(categories['completed'])}"
            f"\nOverdue: {len(categories['overdue'])}"
            f"\nUpcoming: {len(categories['upcoming'])}"
        )

        return {
            "success": True,
            "agent": "FollowupAgent",
            "followups": filtered_followups,
            "categories": categories,
            "filter": requested_filter,
            "message": message
        }

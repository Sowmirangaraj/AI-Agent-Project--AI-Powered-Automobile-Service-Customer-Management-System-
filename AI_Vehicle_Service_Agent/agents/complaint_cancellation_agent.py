
import json
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
COMPLAINT_FILE = DATA_DIR / "complaints.json"


class ComplaintCancellationAgent:

    def __init__(self):
        self.agent_name = "Complaint Cancellation Agent"

    # Load complaints
    def load_complaints(self):

        if not COMPLAINT_FILE.exists():
            return []

        try:
            with open(COMPLAINT_FILE, "r") as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError):
            return []

    # Save complaints
    def save_complaints(self, complaints):

        with open(COMPLAINT_FILE, "w") as file:
            json.dump(complaints, file, indent=4)

    # Cancel complaint
    def cancel_complaint(self, complaint_id):

        if not complaint_id or not str(complaint_id).strip():
            return {
                "success": False,
                "agent": self.agent_name,
                "message": "Please provide your complaint ID.",
                "needs_details": True
            }

        complaints = self.load_complaints()

        for complaint in complaints:

            existing_id = complaint.get("complaint_id", "")

            if existing_id.upper() == str(complaint_id).strip().upper():

                current_status = complaint.get(
                    "status", "OPEN"
                ).upper()

                # Prevent repeated cancellation
                if current_status == "CANCELLED":
                    return {
                        "success": False,
                        "agent": self.agent_name,
                        "complaint_id": existing_id,
                        "status": "CANCELLED",
                        "message": "This complaint has already been cancelled."
                    }

                # Only OPEN complaints can be cancelled
                if current_status != "OPEN":
                    return {
                        "success": False,
                        "agent": self.agent_name,
                        "complaint_id": existing_id,
                        "status": current_status,
                        "message": (
                            "This complaint cannot be cancelled "
                            f"because its status is {current_status}."
                        )
                    }

                complaint["status"] = "CANCELLED"

                complaint["cancelled_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )

                self.save_complaints(complaints)

                return {
                    "success": True,
                    "agent": self.agent_name,
                    "complaint_id": existing_id,
                    "status": "CANCELLED",
                    "message": (
                        "Your complaint has been cancelled successfully."
                    )
                }

        return {
            "success": False,
            "agent": self.agent_name,
            "message": (
                f"No complaint found with ID {complaint_id}."
            )
        }

    # Main processing method
    def process(self, request):

        complaint_id = request.get("complaint_id")

        return self.cancel_complaint(complaint_id)

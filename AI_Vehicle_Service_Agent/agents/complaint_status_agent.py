
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
COMPLAINT_FILE = DATA_DIR / "complaints.json"


class ComplaintStatusAgent:

    def __init__(self):
        self.agent_name = "Complaint Status Agent"

    # Load complaint records
    def load_complaints(self):

        if not COMPLAINT_FILE.exists():
            return []

        try:
            with open(COMPLAINT_FILE, "r") as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError):
            return []

    # Check complaint status
    def check_status(self, complaint_id):

        if not complaint_id:
            return {
                "success": False,
                "agent": self.agent_name,
                "message": "Please provide your complaint ID.",
                "needs_details": True
            }

        complaints = self.load_complaints()

        for complaint in complaints:

            if complaint["complaint_id"].upper() == complaint_id.strip().upper():

                return {
                    "success": True,
                    "agent": self.agent_name,
                    "complaint_id": complaint["complaint_id"],
                    "customer_name": complaint.get("customer_name"),
                    "registration_no": complaint.get("registration_no"),
                    "complaint_details": complaint.get("complaint_details"),
                    "status": complaint.get("status"),
                    "created_at": complaint.get("created_at"),
                    "message": (
                        f"Your complaint status is "
                        f"{complaint.get('status')}."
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

        return self.check_status(complaint_id)

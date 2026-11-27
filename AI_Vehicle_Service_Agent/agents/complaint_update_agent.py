
import json
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
COMPLAINT_FILE = DATA_DIR / "complaints.json"


class ComplaintUpdateAgent:

    def __init__(self):
        self.agent_name = "Complaint Update Agent"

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

    # Update complaint
    def update_complaint(self, complaint_id, updated_details):

        if not complaint_id:
            return {
                "success": False,
                "agent": self.agent_name,
                "message": "Please provide your complaint ID.",
                "needs_details": True
            }

        if not updated_details or not updated_details.strip():
            return {
                "success": False,
                "agent": self.agent_name,
                "message": "Please provide the updated complaint details.",
                "needs_details": True
            }

        complaints = self.load_complaints()

        for complaint in complaints:

            if complaint.get("complaint_id", "").upper() == complaint_id.strip().upper():

                complaint["complaint_details"] = updated_details.strip()

                complaint["updated_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )

                self.save_complaints(complaints)

                return {
                    "success": True,
                    "agent": self.agent_name,
                    "complaint_id": complaint["complaint_id"],
                    "updated_details": complaint["complaint_details"],
                    "status": complaint.get("status"),
                    "message": "Your complaint has been updated successfully."
                }

        return {
            "success": False,
            "agent": self.agent_name,
            "message": f"No complaint found with ID {complaint_id}."
        }

    # Main processing method
    def process(self, request):

        complaint_id = request.get("complaint_id")
        updated_details = request.get("updated_details")

        return self.update_complaint(
            complaint_id,
            updated_details
        )

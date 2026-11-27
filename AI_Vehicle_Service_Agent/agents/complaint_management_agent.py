
import json
import uuid
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
COMPLAINT_FILE = DATA_DIR / "complaints.json"


class ComplaintAgent:

    def __init__(self):
        self.agent_name = "Complaint Management Agent"

        DATA_DIR.mkdir(parents=True, exist_ok=True)

        if not COMPLAINT_FILE.exists():
            self.save_complaints([])

    # -------------------------------------------------
    # COMMON METHODS
    # -------------------------------------------------

    def current_time(self):
        return datetime.now().isoformat(timespec="seconds")

    def load_complaints(self):
        try:
            with open(COMPLAINT_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

                if not isinstance(data, list):
                    raise ValueError("Complaint data must be a JSON list.")

                return data

        except json.JSONDecodeError as error:
            raise ValueError(
                f"complaints.json contains invalid JSON: {error}"
            )

    def save_complaints(self, complaints):
        with open(COMPLAINT_FILE, "w", encoding="utf-8") as file:
            json.dump(
                complaints,
                file,
                indent=4,
                ensure_ascii=False
            )

    def normalize_registration(self, registration_no):
        return str(registration_no or "").strip().upper()

    def find_complaint(self, complaints, complaint_id):
        complaint_id = str(complaint_id or "").strip().upper()

        for complaint in complaints:
            if str(complaint.get("complaint_id", "")).upper() == complaint_id:
                return complaint

        return None

    def get_complaint(self, complaint_id):
        complaints = self.load_complaints()
        return self.find_complaint(complaints, complaint_id)

    def response(self, success, message, **kwargs):
        return {
            "success": success,
            "agent": self.agent_name,
            "message": message,
            **kwargs
        }

    # -------------------------------------------------
    # 1. REGISTER COMPLAINT
    # -------------------------------------------------

    def create_complaint(self, customer_details):

        registration_no = self.normalize_registration(
            customer_details.get("registration_no")
        )

        complaint_details = str(
            customer_details.get("complaint_details") or ""
        ).strip()

        customer_name = str(
            customer_details.get("customer_name") or ""
        ).strip()

        if not registration_no or not complaint_details:
            return self.response(
                False,
                "Please provide your vehicle registration number "
                "and complaint details.",
                needs_details=True
            )

        complaints = self.load_complaints()

        complaint_id = f"CMP-{uuid.uuid4().hex[:8].upper()}"

        complaint = {
            "complaint_id": complaint_id,
            "customer_name": customer_name,
            "registration_no": registration_no,
            "complaint_details": complaint_details,
            "status": "OPEN",
            "service_centre_solution": None,
            "created_at": self.current_time(),
            "updated_at": self.current_time(),
            "resolved_at": None,
            "closed_at": None,
            "cancelled_at": None,
            "rating": None,
            "feedback": None
        }

        complaints.append(complaint)
        self.save_complaints(complaints)

        return self.response(
            True,
            f"Your complaint has been registered successfully. "
            f"Your Complaint ID is {complaint_id}.",
            complaint_id=complaint_id,
            status="OPEN",
            complaint=complaint
        )

    # -------------------------------------------------
    # 2. VIEW ALL COMPLAINTS FOR A VEHICLE
    # -------------------------------------------------

    def get_customer_complaints(self, registration_no):

        registration_no = self.normalize_registration(
            registration_no
        )

        if not registration_no:
            return self.response(
                False,
                "Please provide your vehicle registration number."
            )

        complaints = self.load_complaints()

        results = [
            complaint for complaint in complaints
            if self.normalize_registration(
                complaint.get("registration_no")
            ) == registration_no
        ]

        if not results:
            return self.response(
                True,
                f"No complaints found for {registration_no}.",
                complaints=[]
            )

        return self.response(
            True,
            f"Found {len(results)} complaint(s).",
            complaints=results
        )

    # -------------------------------------------------
    # 3. VIEW OPEN COMPLAINTS
    # -------------------------------------------------

    def get_open_complaints(self, registration_no):

        result = self.get_customer_complaints(registration_no)

        if not result["success"]:
            return result

        open_complaints = [
            complaint for complaint in result["complaints"]
            if complaint.get("status") in ["OPEN", "IN_PROGRESS"]
        ]

        return self.response(
            True,
            f"You have {len(open_complaints)} open complaint(s).",
            complaints=open_complaints
        )

    # -------------------------------------------------
    # 4. CHECK COMPLAINT STATUS
    # -------------------------------------------------

    def check_status(self, complaint_id):

        complaint = self.get_complaint(complaint_id)

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found. Please check the ID."
            )

        return self.response(
            True,
            f"Complaint status: {complaint['status']}",
            complaint=complaint,
            status=complaint["status"]
        )

    # -------------------------------------------------
    # 5. GET SERVICE CENTRE SOLUTION
    # -------------------------------------------------

    def get_service_centre_solution(self, complaint_id):

        complaint = self.get_complaint(complaint_id)

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found. Please check the ID."
            )

        solution = complaint.get("service_centre_solution")

        if not solution:
            return self.response(
                True,
                "No service-centre solution has been added yet.",
                complaint=complaint
            )

        return self.response(
            True,
            f"Service-centre solution: {solution}",
            complaint=complaint,
            solution=solution
        )

    # -------------------------------------------------
    # 6. UPDATE COMPLAINT
    # -------------------------------------------------

    def update_complaint(self, complaint_id, new_details):

        new_details = str(new_details or "").strip()

        if not new_details:
            return self.response(
                False,
                "Please provide the updated complaint details."
            )

        complaints = self.load_complaints()

        complaint = self.find_complaint(
            complaints, complaint_id
        )

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found."
            )

        if complaint["status"] in ["RESOLVED", "CLOSED", "CANCELLED"]:
            return self.response(
                False,
                "This complaint cannot be updated because it is "
                f"{complaint['status']}."
            )

        complaint["complaint_details"] = new_details
        complaint["updated_at"] = self.current_time()

        self.save_complaints(complaints)

        return self.response(
            True,
            "Your complaint details have been updated successfully.",
            complaint=complaint
        )

    # -------------------------------------------------
    # 7. CANCEL COMPLAINT
    # -------------------------------------------------

    def cancel_complaint(self, complaint_id):

        complaints = self.load_complaints()

        complaint = self.find_complaint(
            complaints, complaint_id
        )

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found."
            )

        if complaint["status"] in ["CLOSED", "CANCELLED"]:
            return self.response(
                False,
                f"This complaint is already {complaint['status']}."
            )

        complaint["status"] = "CANCELLED"
        complaint["cancelled_at"] = self.current_time()
        complaint["updated_at"] = self.current_time()

        self.save_complaints(complaints)

        return self.response(
            True,
            "Your complaint has been cancelled successfully.",
            complaint=complaint
        )

    # -------------------------------------------------
    # 8. ADD SERVICE CENTRE SOLUTION
    # -------------------------------------------------

    def add_service_centre_solution(self, complaint_id, solution):

        solution = str(solution or "").strip()

        if not solution:
            return self.response(
                False,
                "Please provide the service-centre solution."
            )

        complaints = self.load_complaints()

        complaint = self.find_complaint(
            complaints, complaint_id
        )

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found."
            )

        if complaint["status"] not in ["OPEN", "IN_PROGRESS"]:
            return self.response(
                False,
                f"Cannot resolve a complaint with status "
                f"{complaint['status']}."
            )

        complaint["service_centre_solution"] = solution
        complaint["status"] = "RESOLVED"
        complaint["resolved_at"] = self.current_time()
        complaint["updated_at"] = self.current_time()

        self.save_complaints(complaints)

        return self.response(
            True,
            "Service-centre solution added successfully. "
            "Complaint status is now RESOLVED.",
            complaint=complaint
        )

    # -------------------------------------------------
    # 9. CUSTOMER FEEDBACK AND RATING
    # -------------------------------------------------

    def close_complaint_with_rating(
        self, complaint_id, rating, feedback=""
    ):

        try:
            rating = int(rating)
        except (TypeError, ValueError):
            return self.response(
                False,
                "Please provide a rating between 1 and 5."
            )

        if rating < 1 or rating > 5:
            return self.response(
                False,
                "Rating must be between 1 and 5."
            )

        complaints = self.load_complaints()

        complaint = self.find_complaint(
            complaints, complaint_id
        )

        if not complaint:
            return self.response(
                False,
                "Complaint ID not found."
            )

        if complaint["status"] != "RESOLVED":
            return self.response(
                False,
                "Feedback can only be submitted after the "
                "complaint has been resolved."
            )

        complaint["rating"] = rating
        complaint["feedback"] = str(feedback or "").strip()
        complaint["status"] = "CLOSED"
        complaint["closed_at"] = self.current_time()
        complaint["updated_at"] = self.current_time()

        self.save_complaints(complaints)

        return self.response(
            True,
            "Thank you for your valuable feedback. "
            "Your complaint is now CLOSED.",
            complaint=complaint
        )

    # -------------------------------------------------
    # 10. PROCESS REQUESTS
    # -------------------------------------------------

    def process(self, request):

        if not isinstance(request, dict):
            return self.response(
                False,
                "Invalid complaint request."
            )

        action = str(
            request.get("action") or "CREATE"
        ).strip().upper()

        # Existing conversation-agent compatibility
        if "customer_details" in request:
            return self.create_complaint(
                request.get("customer_details") or {}
            )

        if action == "CREATE":
            return self.create_complaint(
                request.get("customer_details", {})
            )

        elif action == "VIEW":
            return self.get_customer_complaints(
                request.get("registration_no")
            )

        elif action == "VIEW_OPEN":
            return self.get_open_complaints(
                request.get("registration_no")
            )

        elif action == "STATUS":
            return self.check_status(
                request.get("complaint_id")
            )

        elif action == "GET_SOLUTION":
            return self.get_service_centre_solution(
                request.get("complaint_id")
            )

        elif action == "UPDATE":
            return self.update_complaint(
                request.get("complaint_id"),
                request.get("complaint_details")
            )

        elif action == "CANCEL":
            return self.cancel_complaint(
                request.get("complaint_id")
            )

        elif action == "ADD_SOLUTION":
            return self.add_service_centre_solution(
                request.get("complaint_id"),
                request.get("solution")
            )

        elif action == "FEEDBACK":
            return self.close_complaint_with_rating(
                request.get("complaint_id"),
                request.get("rating"),
                request.get("feedback", "")
            )

        return self.response(
            False,
            f"Unknown complaint action: {action}"
        )

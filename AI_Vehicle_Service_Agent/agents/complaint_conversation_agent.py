
import re

from agents.complaint_management_agent import ComplaintAgent


class ComplaintConversationAgent:

    def __init__(self):

        self.complaint_agent = ComplaintAgent()

        self.pending_action = None
        self.current_step = None

        self.customer_details = {}
        self.complaint_id = None

    # -------------------------------------------------
    # COMMON METHODS
    # -------------------------------------------------

    def reset_conversation(self):

        self.pending_action = None
        self.current_step = None

        self.customer_details = {}
        self.complaint_id = None

    def get_message(self, result):

        if isinstance(result, dict):
            return result.get("message", str(result))

        return str(result)

    def normalize_registration(self, registration_no):

        registration_no = str(
            registration_no or ""
        ).strip().upper()

        registration_no = re.sub(
            r"[\s-]+", "", registration_no
        )

        if not re.fullmatch(
            r"[A-Z]{2}\d{1,2}[A-Z]{0,3}\d{1,4}",
            registration_no
        ):
            return None

        return registration_no

    def normalize_complaint_id(self, complaint_id):

        complaint_id = str(
            complaint_id or ""
        ).strip().upper()

        if not re.fullmatch(
            r"CMP-[A-F0-9]{8}",
            complaint_id
        ):
            return None

        return complaint_id

    # -------------------------------------------------
    # COMPLAINT MENU
    # -------------------------------------------------

    def get_complaint_menu(self):

        return (
            "Welcome to Complaint Management!\n\n"
            "Please select an option:\n\n"
            "1. Register a new complaint\n"
            "2. View open complaints\n"
            "3. Check complaint status\n"
            "4. Get service-centre solution\n"
            "5. Update complaint\n"
            "6. Cancel complaint\n"
            "7. Give complaint feedback\n\n"
            "Please enter your choice (1-7)."
        )

    # -------------------------------------------------
    # DETECT MENU INTENT
    # -------------------------------------------------

    def detect_intent(self, message):

        message = str(message or "").strip().lower()

        menu_mapping = {
            "1": "CREATE_COMPLAINT",
            "2": "VIEW_OPEN_COMPLAINTS",
            "3": "CHECK_COMPLAINT_STATUS",
            "4": "GET_COMPLAINT_SOLUTION",
            "5": "UPDATE_COMPLAINT",
            "6": "CANCEL_COMPLAINT",
            "7": "GIVE_COMPLAINT_FEEDBACK"
        }

        if message in menu_mapping:
            return menu_mapping[message]

        if any(word in message for word in [
            "register", "create", "new complaint"
        ]):
            return "CREATE_COMPLAINT"

        if (
            "open complaint" in message
            or "my complaints" in message
        ):
            return "VIEW_OPEN_COMPLAINTS"

        if "status" in message:
            return "CHECK_COMPLAINT_STATUS"

        if "solution" in message:
            return "GET_COMPLAINT_SOLUTION"

        if "update" in message:
            return "UPDATE_COMPLAINT"

        if "cancel" in message:
            return "CANCEL_COMPLAINT"

        if "feedback" in message or "rating" in message:
            return "GIVE_COMPLAINT_FEEDBACK"

        return None

    # -------------------------------------------------
    # START COMPLAINT ACTION
    # -------------------------------------------------

    def start_action(self, intent):

        self.reset_conversation()
        self.pending_action = intent

        if intent == "CREATE_COMPLAINT":

            self.current_step = "registration_no"

            return "Please provide your vehicle registration number."

        elif intent == "VIEW_OPEN_COMPLAINTS":

            self.current_step = "registration_no"

            return "Please provide your vehicle registration number."

        elif intent == "CHECK_COMPLAINT_STATUS":

            self.current_step = "complaint_id"

            return "Please provide your complaint ID."

        elif intent == "GET_COMPLAINT_SOLUTION":

            self.current_step = "complaint_id"

            return "Please provide your complaint ID."

        elif intent == "UPDATE_COMPLAINT":

            self.current_step = "complaint_id"

            return "Please provide your complaint ID."

        elif intent == "CANCEL_COMPLAINT":

            self.current_step = "complaint_id"

            return "Please provide your complaint ID."

        elif intent == "GIVE_COMPLAINT_FEEDBACK":

            self.current_step = "complaint_id"

            return "Please provide your complaint ID."

        self.reset_conversation()

        return "Invalid complaint option."

    # -------------------------------------------------
    # PROCESS COMPLAINT ID
    # -------------------------------------------------

    def process_complaint_id(self, message):

        complaint_id = self.normalize_complaint_id(message)

        if not complaint_id:
            return (
                "Invalid complaint ID format. "
                "Please enter a valid ID, for example CMP-DCD4AD23."
            )

        return complaint_id

    # -------------------------------------------------
    # 1. REGISTER COMPLAINT
    # -------------------------------------------------

    def handle_create_complaint(self, message):

        if self.current_step == "registration_no":

            registration_no = self.normalize_registration(message)

            if not registration_no:
                return (
                    "Invalid vehicle registration number. "
                    "Please provide a valid registration number."
                )

            self.customer_details["registration_no"] = registration_no

            self.current_step = "customer_name"

            return "Please provide your name."

        if self.current_step == "customer_name":

            if not message:
                return "Please provide your name."

            self.customer_details["customer_name"] = message

            self.current_step = "complaint_details"

            return "Please describe your vehicle complaint."

        if self.current_step == "complaint_details":

            if not message:
                return "Please describe your vehicle complaint."

            self.customer_details["complaint_details"] = message

            result = self.complaint_agent.process({
                "action": "CREATE",
                "customer_details": self.customer_details
            })

            self.reset_conversation()

            return self.get_message(result)

        return "Please provide the requested complaint details."

    # -------------------------------------------------
    # 2. VIEW OPEN COMPLAINTS
    # -------------------------------------------------

    def handle_view_open_complaints(self, message):

        registration_no = self.normalize_registration(message)

        if not registration_no:
            return (
                "Invalid vehicle registration number. "
                "Please provide a valid registration number."
            )

        result = self.complaint_agent.process({
            "action": "VIEW_OPEN",
            "registration_no": registration_no
        })

        self.reset_conversation()

        return self.get_message(result)

    # -------------------------------------------------
    # 3. CHECK COMPLAINT STATUS
    # -------------------------------------------------

    def handle_check_status(self, message):

        complaint_id = self.process_complaint_id(message)

        if not complaint_id:
            return (
                "Invalid complaint ID format. "
                "Please enter your complaint ID again."
            )

        result = self.complaint_agent.process({
            "action": "STATUS",
            "complaint_id": complaint_id
        })

        self.reset_conversation()

        return self.get_message(result)

    # -------------------------------------------------
    # 4. GET SERVICE CENTRE SOLUTION
    # -------------------------------------------------

    def handle_get_solution(self, message):

        complaint_id = self.process_complaint_id(message)

        if not complaint_id:
            return (
                "Invalid complaint ID format. "
                "Please enter your complaint ID again."
            )

        result = self.complaint_agent.process({
            "action": "GET_SOLUTION",
            "complaint_id": complaint_id
        })

        self.reset_conversation()

        return self.get_message(result)

    # -------------------------------------------------
    # 5. UPDATE COMPLAINT
    # -------------------------------------------------

    def handle_update_complaint(self, message):

        if self.current_step == "complaint_id":

            complaint_id = self.process_complaint_id(message)

            if not complaint_id:
                return (
                    "Invalid complaint ID format. "
                    "Please enter your complaint ID again."
                )

            result = self.complaint_agent.process({
                "action": "STATUS",
                "complaint_id": complaint_id
            })

            if not result.get("success"):
                self.reset_conversation()
                return self.get_message(result)

            complaint = result.get("complaint")

            if not complaint:
                self.reset_conversation()
                return "Complaint details could not be retrieved."

            if complaint.get("status") in [
                "RESOLVED", "CLOSED", "CANCELLED"
            ]:
                self.reset_conversation()

                return (
                    "This complaint cannot be updated because it is "
                    f"{complaint.get('status')}."
                )

            self.complaint_id = complaint_id
            self.current_step = "updated_details"

            return "Please provide your updated complaint details."

        if self.current_step == "updated_details":

            if not message:
                return "Please provide your updated complaint details."

            result = self.complaint_agent.process({
                "action": "UPDATE",
                "complaint_id": self.complaint_id,
                "complaint_details": message
            })

            self.reset_conversation()

            return self.get_message(result)

        return "Please provide your complaint ID."

    # -------------------------------------------------
    # 6. CANCEL COMPLAINT
    # -------------------------------------------------

    def handle_cancel_complaint(self, message):

        complaint_id = self.process_complaint_id(message)

        if not complaint_id:
            return (
                "Invalid complaint ID format. "
                "Please enter your complaint ID again."
            )

        result = self.complaint_agent.process({
            "action": "CANCEL",
            "complaint_id": complaint_id
        })

        self.reset_conversation()

        return self.get_message(result)

    # -------------------------------------------------
    # 7. CUSTOMER FEEDBACK
    # -------------------------------------------------

    def handle_feedback(self, message):

        if self.current_step in ["complaint_id", "feedback_id"]:
            complaint_id = self.process_complaint_id(message)

            if not complaint_id:
                return (
                    "Invalid complaint ID format. "
                    "Please enter your complaint ID again."
                )

            result = self.complaint_agent.process({
                "action": "STATUS",
                "complaint_id": complaint_id
            })

            if not result.get("success"):
                self.reset_conversation()
                return self.get_message(result)

            complaint = result.get("complaint")

            if not complaint:
                self.reset_conversation()
                return "Complaint details could not be retrieved."

            if complaint.get("status") != "RESOLVED":
                self.reset_conversation()

                return (
                    "Feedback can only be submitted after the "
                    "complaint has been resolved."
                )

            self.complaint_id = complaint_id
            self.current_step = "rating"

            return "Please provide your rating between 1 and 5."

        if self.current_step == "rating":

            try:
                rating = int(message)
            except ValueError:
                return "Please provide a valid rating between 1 and 5."

            if rating < 1 or rating > 5:
                return "Rating must be between 1 and 5."

            self.customer_details["rating"] = rating

            self.current_step = "feedback"

            return (
                "Please share your feedback about the service. "
                "Type SKIP if you do not want to add comments."
            )

        if self.current_step == "feedback":

            feedback = ""

            if message.upper() != "SKIP":
                feedback = message

            result = self.complaint_agent.process({
                "action": "FEEDBACK",
                "complaint_id": self.complaint_id,
                "rating": self.customer_details.get("rating"),
                "feedback": feedback
            })

            self.reset_conversation()

            return self.get_message(result)

        return "Please provide your complaint ID."

    # -------------------------------------------------
    # MAIN CONVERSATION HANDLER
    # -------------------------------------------------

    def process(self, message):

        message = str(message or "").strip()
        print("\n--- COMPLAINT DEBUG ---")
        print("Message:", message)
        print("Pending Action:", self.pending_action)
        print("Current Step:", self.current_step)
        print("Complaint ID:", self.complaint_id)
        # Start a new complaint conversation
        if not self.pending_action:

            intent = self.detect_intent(message)

            if not intent:
                return self.get_complaint_menu()

            return self.start_action(intent)

        # Continue existing complaint conversation.
        # Routing depends on pending_action, not the
        # classifier's intent for the customer's reply.

        if self.pending_action == "CREATE_COMPLAINT":
            return self.handle_create_complaint(message)

        elif self.pending_action == "VIEW_OPEN_COMPLAINTS":
            return self.handle_view_open_complaints(message)

        elif self.pending_action == "CHECK_COMPLAINT_STATUS":
            return self.handle_check_status(message)

        elif self.pending_action == "GET_COMPLAINT_SOLUTION":
            return self.handle_get_solution(message)

        elif self.pending_action == "UPDATE_COMPLAINT":
            return self.handle_update_complaint(message)

        elif self.pending_action == "CANCEL_COMPLAINT":
            return self.handle_cancel_complaint(message)

        elif self.pending_action == "GIVE_COMPLAINT_FEEDBACK":
            return self.handle_feedback(message)

        self.reset_conversation()

        return "Unknown complaint action. Please try again."

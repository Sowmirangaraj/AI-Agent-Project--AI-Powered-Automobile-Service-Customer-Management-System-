
import re
from services.openai_service import OpenAIService


class IntentClassifier:

    def __init__(self):
        self.openai_service = OpenAIService()

    # --------------------------------------------------
    # 1. EXTRACT VEHICLE REGISTRATION NUMBER
    # --------------------------------------------------
    def extract_registration(self, message):

        pattern = (
            r"\b[A-Z]{2}\s*-?\s*\d{1,2}\s*-?\s*"
            r"[A-Z]{0,3}\s*-?\s*\d{1,4}\b"
        )

        match = re.search(pattern, message.upper())

        if match:
            return re.sub(r"[\s-]+", "", match.group())

        return None

    # --------------------------------------------------
    # 2. EXTRACT FOLLOW-UP ID
    # --------------------------------------------------
    def extract_followup_id(self, message):

        pattern = r"\b(?:FU|FUP|FOLLOWUP)-?[A-Z0-9]+\b"

        match = re.search(pattern, message.upper())

        return match.group() if match else None

    # --------------------------------------------------
    # 3. EXTRACT BOOKING ID
    # --------------------------------------------------
    def extract_booking_id(self, message):

        pattern = r"\b(?:BK|BOOKING|APT)-?[A-Z0-9]+\b"

        match = re.search(pattern, message.upper())

        return match.group() if match else None

    # --------------------------------------------------
    # 4. COMPLAINT INTENT DETECTION
    # --------------------------------------------------
    def detect_complaint_intent(self, message_lower):

        if any(x in message_lower for x in [
            "cancel my complaint",
            "cancel complaint",
            "withdraw my complaint"
        ]):
            return "CANCEL_COMPLAINT"

        if any(x in message_lower for x in [
            "give feedback",
            "submit feedback",
            "rate my service",
            "rate the service",
            "provide feedback",
            "i want to give feedback"
        ]):
            return "GIVE_COMPLAINT_FEEDBACK"

        if any(x in message_lower for x in [
            "show complaint solution",
            "show my complaint solution",
            "show the solution",
            "complaint solution",
            "what is the solution",
            "resolution details"
        ]):
            return "GET_COMPLAINT_SOLUTION"

        if any(x in message_lower for x in [
            "check complaint status",
            "complaint status",
            "status of my complaint",
            "track my complaint"
        ]):
            return "CHECK_COMPLAINT_STATUS"

        if any(x in message_lower for x in [
            "show my complaints",
            "view my complaints",
            "list my complaints",
            "open complaints",
            "show open complaints"
        ]):
            return "VIEW_OPEN_COMPLAINTS"

        if any(x in message_lower for x in [
            "register a complaint",
            "raise a complaint",
            "create a complaint",
            "submit a complaint",
            "i have a complaint"
        ]):
            return "CREATE_COMPLAINT"

        if any(x in message_lower for x in [
            "complaint",
            "problem with my vehicle",
            "issue with my vehicle"
        ]):
            return "COMPLAINT"

        return None

    # --------------------------------------------------
    # 5. PICKUP AND DROP INTENT DETECTION
    # --------------------------------------------------
    def detect_pickup_drop_intent(self, message_lower):

        if any(x in message_lower for x in [
            "cancel pickup",
            "cancel my pickup",
            "cancel vehicle pickup"
        ]):
            return "CANCEL_PICKUP"

        if any(x in message_lower for x in [
            "pickup status",
            "check pickup",
            "track pickup",
            "where is my vehicle pickup"
        ]):
            return "PICKUP_STATUS"

        if any(x in message_lower for x in [
            "request pickup",
            "vehicle pickup",
            "pick up my vehicle",
            "pickup my car",
            "need pickup",
            "arrange pickup",
            "book pickup",
            "book a pickup",
            "schedule pickup",
            "schedule a pickup",
            "book pickup for my vehicle"
        ]):
            return "PICKUP_REQUEST"

        if any(x in message_lower for x in [
            "request drop",
            "vehicle drop",
            "drop my vehicle",
            "need vehicle drop",
            "arrange drop",
            "book vehicle drop",
            "schedule vehicle drop"
        ]):
            return "DROP_REQUEST"

        return None

    # --------------------------------------------------
    # 6. SERVICE HISTORY INTENT
    # --------------------------------------------------
    def detect_service_history_intent(self, message_lower):

        if any(x in message_lower for x in [
            "service history",
            "previous service",
            "last service",
            "past service details",
            "service records",
            "vehicle service details"
        ]):
            return "SERVICE_HISTORY"

        return None

    # --------------------------------------------------
    # 7. FOLLOW-UP INTENT
    # --------------------------------------------------
    def detect_followup_intent(self, message_lower):

        # Normalize hyphens and underscores
        message = re.sub(r"[-_]+", " ", message_lower)

        if any(x in message for x in [
            "complete follow up",
            "completed follow up",
            "mark follow up complete",
            "close follow up"
        ]):
            return "COMPLETE_FOLLOWUP"

        if any(x in message for x in [
            "pending follow up",
            "my follow ups",
            "show my pending follow ups",
            "show pending follow ups",
            "follow up status",
            "show follow ups",
            "followup status"
        ]):
            return "PENDING_FOLLOWUP"

        return None

    # --------------------------------------------------
    # 8. INSURANCE INTENT
    # --------------------------------------------------
    def detect_insurance_intent(self, message_lower):

        if any(x in message_lower for x in [
            "insurance cost",
            "insurance premium",
            "insurance price",
            "vehicle insurance",
            "renew insurance",
            "insurance renewal"
        ]):
            return "INSURANCE_COST"

        return None

    # --------------------------------------------------
    # 9. WARRANTY INTENT
    # --------------------------------------------------
    def detect_warranty_intent(self, message_lower):

        if any(x in message_lower for x in [
            "warranty status",
            "check warranty",
            "vehicle warranty",
            "is my vehicle under warranty",
            "warranty details"
        ]):
            return "WARRANTY_CHECK"

        return None

    # --------------------------------------------------
    # 10. OPENAI FALLBACK
    # --------------------------------------------------
    def classify_with_openai(self, message):

        try:
            # Use the actual method from OpenAIService
            result = self.openai_service.classify_customer_message(
                message
            )

            if isinstance(result, dict):
                return result

        except Exception as error:
            print("OpenAI classification error:", error)

        return {"intent": "UNKNOWN"}

    # --------------------------------------------------
    # 11. MAIN CLASSIFICATION METHOD
    # --------------------------------------------------
    def classify(self, message):

        if not isinstance(message, str) or not message.strip():
            return {"intent": "UNKNOWN"}

        message_lower = message.lower().strip()

        # ----------------------------------------------
        # Acknowledgements
        # ----------------------------------------------
        acknowledgement_words = [
            "tq",
            "thx",
            "thanks",
            "thank you",
            "thank u",
            "ok",
            "okay",
            "got it"
        ]

        if message_lower in acknowledgement_words:
            return {
                "intent": "GENERAL_SERVICE",
                "message_type": "ACKNOWLEDGEMENT",
                "summary": "Customer sent a conversational acknowledgement."
            }

        # ----------------------------------------------
        # Extract customer information
        # ----------------------------------------------
        registration_no = self.extract_registration(message)
        followup_id = self.extract_followup_id(message)
        booking_id = self.extract_booking_id(message)

        # ----------------------------------------------
        # Complaint
        # ----------------------------------------------
        intent = self.detect_complaint_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # Pickup and Drop
        # ----------------------------------------------
        intent = self.detect_pickup_drop_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # Service History
        # ----------------------------------------------
        intent = self.detect_service_history_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # Follow-up
        # ----------------------------------------------
        intent = self.detect_followup_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "followup_id": followup_id,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # Insurance
        # ----------------------------------------------
        intent = self.detect_insurance_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # Warranty
        # ----------------------------------------------
        intent = self.detect_warranty_intent(message_lower)

        if intent:
            return {
                "intent": intent,
                "registration_no": registration_no
            }

        # ----------------------------------------------
        # OpenAI fallback
        # ----------------------------------------------
        result = self.classify_with_openai(message)

        if not isinstance(result, dict):
            result = {"intent": "UNKNOWN"}

        # Preserve extracted information if available
        if not result.get("registration_no"):
            result["registration_no"] = registration_no

        if not result.get("followup_id"):
            result["followup_id"] = followup_id

        if not result.get("booking_id"):
            result["booking_id"] = booking_id

        return result

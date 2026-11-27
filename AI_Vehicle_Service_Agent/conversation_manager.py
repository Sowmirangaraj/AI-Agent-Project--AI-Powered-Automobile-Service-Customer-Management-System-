
import re


class ConversationManager:

    def __init__(self):
        self.sessions = {}

    # Find vehicle model from available models
    def find_vehicle_model(self, message, available_models):

        for model in available_models:
            pattern = rf"(?<!\w){re.escape(model)}(?!\w)"

            if re.search(pattern, message, re.IGNORECASE):
                return model

        return None

    # Extract customer's answer for the pending field
    def extract_answer(self, field, message, available_models=None):

        message = message.strip()

        if field == "vehicle_model" and available_models:
            model = self.find_vehicle_model(
                message,
                available_models
            )

            if model:
                return model

        # Basic registration number validation
        if field == "registration_no":
            registration = message.upper().replace(" ", "")

            if re.fullmatch(
                r"[A-Z]{2}\d{1,2}[A-Z]{0,3}\d{1,4}",
                registration
            ):
                return registration

            return None

        # For other fields, retain the customer's answer
        if message:
            return message

        return None

    def process_message(
        self,
        session_id,
        message,
        classify_callback,
        route_callback
    ):

        message = message.strip()

        # Check existing session
        session = self.sessions.get(session_id, {})

        pending_request = session.get("pending_request")

        # Handle cancellation
        if message.lower() in ["cancel", "cancel request"]:

            self.sessions.pop(session_id, None)

            return {
                "success": True,
                "message": "Your pending request has been cancelled."
            }

        # --------------------------------
        # STEP 1: Handle pending request
        # --------------------------------

        if pending_request:

            missing_fields = session.get("missing_fields", [])

            available_models = session.get(
                "available_models", []
            )

            # Identify the next missing field
            if not missing_fields:
                return {
                    "success": False,
                    "message": "No pending information was found."
                }

            current_field = missing_fields[0]

            # Extract customer's answer
            answer = self.extract_answer(
                current_field,
                message,
                available_models
            )

            # Invalid answer
            if not answer:
                return {
                    "success": False,
                    "needs_details": True,
                    "message": (
                        f"Please provide a valid "
                        f"{current_field.replace('_', ' ')}."
                    )
                }

            # Update original request
            pending_request[current_field] = answer

            # Remove completed field
            missing_fields.pop(0)

            # --------------------------------
            # STEP 2: Route updated request
            # --------------------------------

            result = route_callback(pending_request)

            # Check if more information is needed
            if result.get("needs_vehicle_model"):

                new_missing_fields = ["vehicle_model"]

                new_available_models = result.get(
                    "available_models", []
                )

            elif result.get("needs_details"):

                new_missing_fields = result.get(
                    "missing_fields", []
                )

                new_available_models = []

            else:
                # Request completed
                self.sessions.pop(session_id, None)
                return result

            # --------------------------------
            # STEP 3: Save updated session
            # --------------------------------

            self.sessions[session_id] = {
                "pending_request": pending_request,
                "missing_fields": new_missing_fields,
                "available_models": new_available_models
            }

            return result

        # --------------------------------
        # STEP 4: Classify new request
        # --------------------------------

        classification = classify_callback(message)

        # Route to appropriate agent
        result = route_callback(classification)

        # --------------------------------
        # STEP 5: Save pending request
        # --------------------------------

        if result.get("needs_vehicle_model"):

            self.sessions[session_id] = {
                "pending_request": classification.copy(),
                "missing_fields": ["vehicle_model"],
                "available_models": result.get(
                    "available_models", []
                )
            }

        elif result.get("needs_details"):

            self.sessions[session_id] = {
                "pending_request": classification.copy(),
                "missing_fields": result.get(
                    "missing_fields", []
                ),
                "available_models": []
            }

        return result

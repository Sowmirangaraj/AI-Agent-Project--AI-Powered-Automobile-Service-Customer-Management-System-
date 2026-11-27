
from agents.service_cost_agent import ServiceCostAgent
from agents.appointment_booking_agent import AppointmentBookingAgent
from agents.appointment_management_agent import AppointmentManagementAgent
from agents.pickup_drop_agent import PickupDropAgent
from agents.complaint_conversation_agent import ComplaintConversationAgent
from agents.service_history_agent import ServiceHistoryAgent
from agents.followup_agent import FollowupAgent
from agents.insurance_agent import InsuranceAgent
from agents.warranty_agent import WarrantyAgent


class IntentRouter:

    def __init__(self):

        # Initialize all agents
        self.service_cost_agent = ServiceCostAgent()
        self.appointment_booking_agent = AppointmentBookingAgent()
        self.appointment_management_agent = AppointmentManagementAgent()
        self.pickup_drop_agent = PickupDropAgent()
        self.service_history_agent = ServiceHistoryAgent()
        self.followup_agent = FollowupAgent()
        self.insurance_agent = InsuranceAgent()
        self.warranty_agent = WarrantyAgent()

        # Separate complaint conversation for each session
        self.complaint_agents = {}

        # Pending service cost requests
        self.pending_cost_requests = {}

        # Intent-to-agent mapping
        self.agent_mapping = {

            # Appointment
            "BOOK_APPOINTMENT": "AppointmentBookingAgent",
            "RESCHEDULE_APPOINTMENT": "AppointmentManagementAgent",
            "CANCEL_APPOINTMENT": "AppointmentManagementAgent",
            "CHECK_STATUS": "AppointmentManagementAgent",

            # Pickup and Drop
            "PICKUP_REQUEST": "PickupDropAgent",
            "DROP_REQUEST": "PickupDropAgent",
            "PICKUP_STATUS": "PickupDropAgent",
            "CANCEL_PICKUP": "PickupDropAgent",

            # Service Cost
            "SERVICE_COST": "ServiceCostAgent",
            "SPARE_PARTS_COST": "ServiceCostAgent",

            # Complaints
            "COMPLAINT": "ComplaintConversationAgent",
            "CREATE_COMPLAINT": "ComplaintConversationAgent",
            "VIEW_OPEN_COMPLAINTS": "ComplaintConversationAgent",
            "CHECK_COMPLAINT_STATUS": "ComplaintConversationAgent",
            "GET_COMPLAINT_SOLUTION": "ComplaintConversationAgent",
            "GIVE_COMPLAINT_FEEDBACK": "ComplaintConversationAgent",
            "UPDATE_COMPLAINT": "ComplaintConversationAgent",
            "CANCEL_COMPLAINT": "ComplaintConversationAgent",

            # Service History
            "SERVICE_HISTORY": "ServiceHistoryAgent",

            # Follow-up
            "PENDING_FOLLOWUP": "FollowupAgent",
            "COMPLETE_FOLLOWUP": "FollowupAgent",

            # Insurance
            "INSURANCE_COST": "InsuranceAgent",

            # Warranty
            "WARRANTY_CHECK": "WarrantyAgent",

            # General
            "GENERAL_SERVICE": None,
            "REPAIR_REQUEST": None,
            "SERVICE_REMINDER": None,
            "UNKNOWN": None
        }

    # -------------------------------------------------
    # GET OR CREATE COMPLAINT AGENT
    # -------------------------------------------------

    def get_complaint_agent(self, session_id):

        if session_id not in self.complaint_agents:

            self.complaint_agents[session_id] = (
                ComplaintConversationAgent()
            )

        return self.complaint_agents[session_id]

    # -------------------------------------------------
    # STANDARD RESPONSE
    # -------------------------------------------------

    def create_response(
        self,
        success,
        intent,
        agent,
        message
    ):

        return {
            "success": success,
            "intent": intent,
            "agent": agent,
            "message": message
        }

    # -------------------------------------------------
    # START DIRECT COMPLAINT ACTION
    # -------------------------------------------------

    def start_complaint_action(
        self,
        complaint_agent,
        intent,
        message
    ):

        complaint_steps = {

            "CREATE_COMPLAINT": (
                "CREATE_COMPLAINT",
                "registration_no",
                "Please provide your vehicle registration number."
            ),

            "VIEW_OPEN_COMPLAINTS": (
                "VIEW_OPEN_COMPLAINTS",
                "view_registration",
                "Please provide your vehicle registration number."
            ),

            "CHECK_COMPLAINT_STATUS": (
                "CHECK_COMPLAINT_STATUS",
                "status_id",
                "Please provide your complaint ID."
            ),

            "GET_COMPLAINT_SOLUTION": (
                "GET_COMPLAINT_SOLUTION",
                "solution_id",
                "Please provide your complaint ID."
            ),

            "UPDATE_COMPLAINT": (
                "UPDATE_COMPLAINT",
                "update_id",
                "Please provide your complaint ID."
            ),

            "CANCEL_COMPLAINT": (
                "CANCEL_COMPLAINT",
                "cancel_id",
                "Please provide your complaint ID."
            ),

            "GIVE_COMPLAINT_FEEDBACK": (
                "GIVE_COMPLAINT_FEEDBACK",
                "feedback_id",
                "Please provide your complaint ID."
            )
        }

        if intent not in complaint_steps:

            return complaint_agent.process(message)

        action, step, prompt = complaint_steps[intent]

        complaint_agent.reset_conversation()

        complaint_agent.pending_action = action
        complaint_agent.current_step = step

        return prompt

    # -------------------------------------------------
    # CONTINUE SERVICE COST REQUEST
    # -------------------------------------------------

    def continue_cost_request(self, session_id, message):

        pending_data = self.pending_cost_requests.get(session_id)

        if not pending_data:
            return None

        intent = pending_data.get("intent", "SERVICE_COST")

        classification_result = {
            "intent": intent,
            "customer_details": {
                "message": message
            }
        }

        result = self.service_cost_agent.process(
            classification_result
        )

        if isinstance(result, dict):

            if (
                result.get("completed")
                or result.get("success") is False
                or result.get("status") in ["COMPLETED", "DONE"]
            ):

                self.pending_cost_requests.pop(
                    session_id,
                    None
                )

        return self.create_response(
            True,
            intent,
            "ServiceCostAgent",
            result
        )

    # -------------------------------------------------
    # MAIN ROUTING FUNCTION
    # -------------------------------------------------

    def route(
        self,
        classification_result,
        message=None,
        session_id="default"
    ):

        # Get detected intent
        if isinstance(classification_result, dict):

            intent = str(
                classification_result.get("intent", "UNKNOWN")
            ).strip().upper()

        else:

            intent = str(
                classification_result or "UNKNOWN"
            ).strip().upper()

            classification_result = {
                "intent": intent,
                "customer_details": {}
            }

        if message is None:
            message = ""

        # -------------------------------------------------
        # 1. CONTINUE APPOINTMENT BOOKING
        # -------------------------------------------------

        if (
            hasattr(self.appointment_booking_agent, "sessions")
            and session_id in self.appointment_booking_agent.sessions
        ):

            result = self.appointment_booking_agent.process({

                "intent": "BOOK_APPOINTMENT",
                "message": message,
                "session_id": session_id,
                "customer_details": classification_result

            })

            return self.create_response(
                True,
                "BOOK_APPOINTMENT",
                "AppointmentBookingAgent",
                result
            )

        # -------------------------------------------------
        # 2. CONTINUE EXISTING COMPLAINT CONVERSATION
        # -------------------------------------------------

        complaint_agent = self.complaint_agents.get(session_id)

        if (
            complaint_agent is not None
            and complaint_agent.pending_action is not None
        ):

            result = complaint_agent.process(message)

            response = self.create_response(
                True,
                intent,
                "ComplaintConversationAgent",
                result
            )

            if complaint_agent.pending_action is None:

                self.complaint_agents.pop(
                    session_id,
                    None
                )

            return response

        # -------------------------------------------------
        # 3. CONTINUE SERVICE COST REQUEST
        # -------------------------------------------------

        if session_id in self.pending_cost_requests:

            return self.continue_cost_request(
                session_id,
                message
            )

        # -------------------------------------------------
        # 4. HANDLE CUSTOMER ACKNOWLEDGEMENTS
        # -------------------------------------------------

        if classification_result.get("message_type") == "ACKNOWLEDGEMENT":

            return self.create_response(
                True,
                intent,
                "IntentRouter",
                "You're welcome! Thank you for using our vehicle service assistant."
            )

        # -------------------------------------------------
        # 5. FIND AGENT
        # -------------------------------------------------

        agent_name = self.agent_mapping.get(intent)

        if agent_name is None:

            return self.create_response(
                False,
                intent,
                "IntentRouter",
                "Sorry, I could not identify the correct service request. "
                "Please explain your requirement."
            )

        # -------------------------------------------------
        # 6. COMPLAINT MANAGEMENT
        # -------------------------------------------------

        if agent_name == "ComplaintConversationAgent":

            complaint_agent = self.get_complaint_agent(
                session_id
            )

            if intent == "COMPLAINT":

                result = complaint_agent.process(message)

            else:

                result = self.start_complaint_action(
                    complaint_agent,
                    intent,
                    message
                )

            return self.create_response(
                True,
                intent,
                "ComplaintConversationAgent",
                result
            )

        # -------------------------------------------------
        # 7. APPOINTMENT BOOKING
        # -------------------------------------------------

        elif agent_name == "AppointmentBookingAgent":

            result = self.appointment_booking_agent.process({

                "intent": intent,
                "message": message,
                "session_id": session_id,
                "customer_details": classification_result

            })

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 8. APPOINTMENT MANAGEMENT
        # -------------------------------------------------

        elif agent_name == "AppointmentManagementAgent":

            result = self.appointment_management_agent.process({

                "intent": intent,
                "customer_details": classification_result

            })

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 9. PICKUP AND DROP
        # -------------------------------------------------

        elif agent_name == "PickupDropAgent":

            result = self.pickup_drop_agent.process({

                "intent": intent,
                "customer_details": classification_result

            })

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 10. SERVICE COST
        # -------------------------------------------------

        elif agent_name == "ServiceCostAgent":

            result = self.service_cost_agent.process({

                "intent": intent,
                "customer_details": classification_result,
                "message": message,
                "session_id": session_id

            })

            if isinstance(result, dict):

                if (
                    result.get("pending")
                    or result.get("requires_input")
                ):

                    self.pending_cost_requests[session_id] = {
                        "intent": intent
                    }

                elif result.get("status") in [
                    "COMPLETED",
                    "DONE"
                ]:

                    self.pending_cost_requests.pop(
                        session_id,
                        None
                    )

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 11. SERVICE HISTORY
        # -------------------------------------------------

        elif agent_name == "ServiceHistoryAgent":

            result = self.service_history_agent.process(
                classification_result
            )

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 12. FOLLOW-UP MANAGEMENT
        # -------------------------------------------------

        elif agent_name == "FollowupAgent":

            result = self.followup_agent.process(
                classification_result
            )

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 13. INSURANCE
        # -------------------------------------------------

        elif agent_name == "InsuranceAgent":

            result = self.insurance_agent.process(
                classification_result
            )

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 14. WARRANTY
        # -------------------------------------------------

        elif agent_name == "WarrantyAgent":

            result = self.warranty_agent.process(
                classification_result
            )

            return self.create_response(
                True,
                intent,
                agent_name,
                result
            )

        # -------------------------------------------------
        # 15. FALLBACK
        # -------------------------------------------------

        return self.create_response(
            False,
            intent,
            "IntentRouter",
            "This request is not connected to an agent yet."
        )


"""Pickup and Drop Agent for automobile customer service."""

import json
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REQUESTS_FILE = PROJECT_ROOT / "data" / "pickup_drop_requests.json"


class PickupDropAgent:

    def __init__(self):
        self.agent_name = "PickupDropAgent"

    def load_requests(self):

        if not REQUESTS_FILE.exists():
            return []

        with open(REQUESTS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def save_requests(self, requests):

        REQUESTS_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(REQUESTS_FILE, "w", encoding="utf-8") as file:
            json.dump(
                requests,
                file,
                indent=4,
                ensure_ascii=False
            )

    def process(self, request):

        details = request.get("customer_details", request)

        intent = request.get(
            "intent",
            details.get("intent", "UNKNOWN")
        )

        # --------------------------------
        # CHECK REQUEST STATUS
        # --------------------------------

        if intent == "CHECK_PICKUP_DROP_STATUS":

            request_id = details.get("request_id")

            if not request_id:
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "needs_details": True,
                    "missing_fields": ["request_id"],
                    "message": "Please provide your pickup or drop request reference number."
                }

            requests = self.load_requests()

            saved_request = next(
                (
                    item for item in requests
                    if item.get("request_id", "").upper()
                    == request_id.strip().upper()
                ),
                None
            )

            if not saved_request:
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "message": f"No pickup or drop request found for {request_id}."
                }

            return {
                "success": True,
                "agent": self.agent_name,
                "request": saved_request,
                "message": (
                    f"Your {saved_request['request_type'].lower()} request "
                    f"status is {saved_request['status']}."
                )
            }

        # --------------------------------
        # CANCEL REQUEST
        # --------------------------------

        elif intent == "CANCEL_PICKUP_DROP_REQUEST":

            request_id = details.get("request_id")

            if not request_id:
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "needs_details": True,
                    "missing_fields": ["request_id"],
                    "message": "Please provide your pickup or drop request reference number."
                }

            requests = self.load_requests()

            saved_request = next(
                (
                    item for item in requests
                    if item.get("request_id", "").upper()
                    == request_id.strip().upper()
                ),
                None
            )

            if not saved_request:
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "message": f"No pickup or drop request found for {request_id}."
                }

            if saved_request.get("status") == "CANCELLED":
                return {
                    "success": False,
                    "agent": self.agent_name,
                    "message": "This pickup or drop request is already cancelled."
                }

            saved_request["status"] = "CANCELLED"

            self.save_requests(requests)

            return {
                "success": True,
                "agent": self.agent_name,
                "request": saved_request,
                "message": (
                    f"Your {saved_request['request_type'].lower()} "
                    f"request {request_id} has been cancelled."
                )
            }

        # --------------------------------
        # CREATE PICKUP OR DROP REQUEST
        # --------------------------------

        if intent == "PICKUP_REQUEST":

            request_type = "PICKUP"

            required_fields = {
                "registration_no": "vehicle registration number",
                "vehicle_model": "vehicle model",
                "pickup_address": "vehicle pickup address",
                "appointment_date": "preferred pickup date",
                "appointment_time": "preferred pickup time"
            }

        elif intent == "DROP_REQUEST":

            request_type = "DROP"

            required_fields = {
                "registration_no": "vehicle registration number",
                "vehicle_model": "vehicle model",
                "drop_address": "vehicle drop address",
                "appointment_date": "preferred drop date",
                "appointment_time": "preferred drop time"
            }

        else:
            return {
                "success": False,
                "agent": self.agent_name,
                "message": "Unsupported pickup or drop request."
            }

        missing_fields = []

        for field, label in required_fields.items():
            if not details.get(field):
                missing_fields.append(field)

        if missing_fields:

            first_field = missing_fields[0]
            label = required_fields[first_field]

            return {
                "success": False,
                "agent": self.agent_name,
                "needs_details": True,
                "missing_fields": missing_fields,
                "message": f"Please provide your {label}."
            }

        request_id = "PDR-" + uuid.uuid4().hex[:8].upper()

        pickup_drop_request = {
            "request_id": request_id,
            "request_type": request_type,
            "registration_no": details["registration_no"],
            "vehicle_model": details["vehicle_model"],
            "pickup_address": details.get("pickup_address"),
            "drop_address": details.get("drop_address"),
            "preferred_date": details["appointment_date"],
            "preferred_time": details["appointment_time"],
            "status": "PENDING_CONFIRMATION"
        }

        requests = self.load_requests()
        requests.append(pickup_drop_request)

        self.save_requests(requests)

        return {
            "success": True,
            "agent": self.agent_name,
            "request": pickup_drop_request,
            "message": (
                f"Your {request_type.lower()} request has been saved. "
                f"Reference: {request_id}. "
                "The request is pending service-centre confirmation."
            )
        }

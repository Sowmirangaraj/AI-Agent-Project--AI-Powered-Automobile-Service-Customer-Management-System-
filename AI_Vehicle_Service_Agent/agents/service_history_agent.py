
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "service_history.json"


class ServiceHistoryAgent:

    def load_data(self):
        if not DATA_FILE.exists():
            return []

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_service_history(self, registration_no):

        records = self.load_data()

        for vehicle in records:
            if vehicle["registration_no"].upper() == registration_no.upper():
                return vehicle

        return None

    def process(self, customer_details):

        registration_no = customer_details.get("registration_no")

        if not registration_no:
            return {
                "success": False,
                "agent": "ServiceHistoryAgent",
                "message": "Please provide your vehicle registration number."
            }

        vehicle = self.get_service_history(registration_no)

        if not vehicle:
            return {
                "success": False,
                "agent": "ServiceHistoryAgent",
                "message": "No service history found for this vehicle."
            }

        history = vehicle["service_records"]

        response = f"Service history for {vehicle['vehicle_model']}:\n"

        for record in history:
            response += (
                f"\nDate: {record['service_date']}"
                f"\nService: {record['service_type']}"
                f"\nAmount: Rs. {record['amount']}"
                f"\nReplaced Parts: {', '.join(record['replaced_parts'])}"
                f"\nService Centre: {record['service_centre']}\n"
            )

        return {
            "success": True,
            "agent": "ServiceHistoryAgent",
            "service_records": history,
            "message": response
        }

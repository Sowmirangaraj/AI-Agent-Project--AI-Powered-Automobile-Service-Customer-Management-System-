
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "insurance.json"


class InsuranceAgent:

    def load_data(self):

        if not DATA_FILE.exists():
            return []

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_insurance_details(self, registration_no):

        data = self.load_data()

        for policy in data:

            if policy["registration_no"].upper() == registration_no.upper():
                return policy

        return None

    def process(self, customer_details):

        registration_no = customer_details.get("registration_no")

        if not registration_no:
            return {
                "success": False,
                "agent": "InsuranceAgent",
                "message": "Please provide your vehicle registration number."
            }

        policy = self.get_insurance_details(registration_no)

        if not policy:
            return {
                "success": False,
                "agent": "InsuranceAgent",
                "message": "No insurance information found for this vehicle."
            }

        message = (
            f"Insurance Details for {policy['vehicle_model']}:\n"
            f"\nProvider: {policy['insurance_provider']}"
            f"\nPolicy Number: {policy['policy_number']}"
            f"\nPolicy Type: {policy['policy_type']}"
            f"\nStart Date: {policy['start_date']}"
            f"\nExpiry Date: {policy['expiry_date']}"
            f"\nPremium Amount: Rs. {policy['premium_amount']}"
            f"\nStatus: {policy['status']}"
        )

        return {
            "success": True,
            "agent": "InsuranceAgent",
            "insurance_details": policy,
            "message": message
        }

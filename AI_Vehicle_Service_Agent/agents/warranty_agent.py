
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "warranty.json"


class WarrantyAgent:

    def load_data(self):

        if not DATA_FILE.exists():
            return []

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_warranty_details(self, registration_no):

        data = self.load_data()

        for warranty in data:

            if warranty["registration_no"].upper() == registration_no.upper():
                return warranty

        return None

    def process(self, customer_details):

        registration_no = customer_details.get("registration_no")

        if not registration_no:
            return {
                "success": False,
                "agent": "WarrantyAgent",
                "message": "Please provide your vehicle registration number."
            }

        warranty = self.get_warranty_details(registration_no)

        if not warranty:
            return {
                "success": False,
                "agent": "WarrantyAgent",
                "message": "No warranty information found for this vehicle."
            }

        coverage = ", ".join(warranty["coverage"])

        message = (
            f"Warranty Details for {warranty['vehicle_model']}:\n"
            f"\nWarranty Type: {warranty['warranty_type']}"
            f"\nStart Date: {warranty['start_date']}"
            f"\nExpiry Date: {warranty['expiry_date']}"
            f"\nCoverage: {coverage}"
            f"\nStatus: {warranty['status']}"
        )

        return {
            "success": True,
            "agent": "WarrantyAgent",
            "warranty_details": warranty,
            "message": message
        }

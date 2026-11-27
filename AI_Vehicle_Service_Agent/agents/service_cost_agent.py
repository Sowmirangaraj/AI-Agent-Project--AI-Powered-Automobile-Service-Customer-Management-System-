
"""Service Cost Agent for automobile customer service."""

import csv
import re
from pathlib import Path


class ServiceCostAgent:

    def __init__(self, csv_path=None):

        self.project_root = Path(__file__).resolve().parents[1]

        if csv_path is None:
            csv_path = (
                self.project_root
                / "data"
                / "spare_parts.csv"
            )

        self.csv_path = Path(csv_path)

        self.pricing_data = self.load_pricing_data()

        self.available_models = sorted({
            str(row.get("vehicle_model", "")).strip()
            for row in self.pricing_data
            if row.get("vehicle_model")
        })

    # --------------------------------------------------
    # 1. LOAD CSV DATA
    # --------------------------------------------------

    def load_pricing_data(self):

        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Pricing file not found: {self.csv_path}"
            )

        with open(
            self.csv_path,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            sample = file.read(2048)
            file.seek(0)

            # Detect comma-separated or tab-separated data.
            delimiter = "\t" if "\t" in sample and "," not in sample else ","

            reader = csv.DictReader(
                file,
                delimiter=delimiter
            )

            required_columns = {
                "intent",
                "brand",
                "vehicle_model",
                "item_name",
                "min_price",
                "max_price",
                "currency"
            }

            if not reader.fieldnames:
                raise ValueError("CSV file has no header.")

            actual_columns = {
                column.strip().lower()
                for column in reader.fieldnames
                if column
            }

            missing_columns = (
                required_columns - actual_columns
            )

            if missing_columns:
                raise ValueError(
                    "Missing CSV columns: "
                    + ", ".join(sorted(missing_columns))
                    + ". Check the CSV header and delimiter."
                )

            return [
                {
                    str(key).strip().lower(): (
                        value.strip() if isinstance(value, str)
                        else value
                    )
                    for key, value in row.items()
                    if key is not None
                }
                for row in reader
                if row
            ]

    # --------------------------------------------------
    # 2. NORMALIZE TEXT
    # --------------------------------------------------

    def normalize_text(self, value):

        value = str(value or "").casefold().strip()

        # Remove quantities such as (1L), (500ml), (4 litre).
        value = re.sub(
            r"\(\s*\d+(?:\.\d+)?\s*"
            r"(?:l|ml|litre|liter|litres|liters)\s*\)",
            " ",
            value
        )

        # Convert punctuation into spaces.
        value = re.sub(r"[^a-z0-9]+", " ", value)

        ignored_words = {
            "change",
            "replace",
            "replacement",
            "cost",
            "price",
            "how",
            "much",
            "for",
            "the",
            "please",
            "a",
            "an"
        }

        words = [
            word
            for word in value.split()
            if word not in ignored_words
        ]

        return " ".join(words)

    # --------------------------------------------------
    # 3. NORMALIZE VEHICLE MODEL
    # --------------------------------------------------

    def normalize_model(self, model):

        return re.sub(
            r"[^a-z0-9]+",
            "",
            str(model or "").casefold()
        )

    # --------------------------------------------------
    # 4. MATCH SPARE PARTS
    # --------------------------------------------------

    def get_matching_parts(self, intent, item_name):

        requested_item = self.normalize_text(item_name)

        if not requested_item:
            return []

        matches = []

        for row in self.pricing_data:

            row_intent = str(
                row.get("intent", "")
            ).strip().upper()

            csv_item = self.normalize_text(
                row.get("item_name", "")
            )

            if (
                row_intent == intent.upper()
                and csv_item == requested_item
            ):
                matches.append(row)

        return matches

    # --------------------------------------------------
    # 5. MATCH VEHICLE MODEL
    # --------------------------------------------------

    def find_price(self, matches, vehicle_model):

        requested_model = self.normalize_model(
            vehicle_model
        )

        for row in matches:

            csv_model = self.normalize_model(
                row.get("vehicle_model", "")
            )

            if csv_model == requested_model:
                return row

        return None

    # --------------------------------------------------
    # 6. FORMAT PRICE RESPONSE
    # --------------------------------------------------

    def format_price_response(self, row):

        item_name = row.get("item_name", "Requested item")
        vehicle_model = row.get("vehicle_model", "")
        currency = row.get("currency", "INR")

        try:
            min_price = float(row.get("min_price", 0))
            max_price = float(row.get("max_price", 0))
        except (TypeError, ValueError):
            return "Price information is not available in the correct format."

        if currency.upper() == "INR":
            price_range = (
                f"₹{min_price:,.0f} - ₹{max_price:,.0f}"
            )
        else:
            price_range = (
                f"{currency} {min_price:,.2f} - "
                f"{currency} {max_price:,.2f}"
            )

        response = (
            f"Estimated cost for {item_name} "
            f"for {vehicle_model}: {price_range}."
        )

        price_type = row.get("price_type", "")
        notes = row.get("notes", "")

        if price_type:
            response += f"\nPrice Type: {price_type}"

        if notes:
            response += f"\nNote: {notes}"

        response += (
            "\n\nThis is an estimate, not a confirmed quotation. "
            "Please verify the vehicle variant, model year, "
            "part availability, taxes and fitment with the service centre."
        )

        return response

    # --------------------------------------------------
    # 7. PROCESS CUSTOMER REQUEST
    # --------------------------------------------------

    def process(self, route_result):

        if not isinstance(route_result, dict):
            return {
                "success": False,
                "message": "Invalid service cost request."
            }

        customer_details = route_result.get(
            "customer_details",
            route_result
        )

        if not isinstance(customer_details, dict):
            customer_details = {}

        intent = str(
            route_result.get(
                "intent",
                customer_details.get("intent", "")
            )
        ).strip().upper()

        if intent not in {
            "SPARE_PARTS_COST",
            "SERVICE_COST"
        }:
            return {
                "success": False,
                "message": "Unsupported cost enquiry."
            }

        # Get the requested item.
        if intent == "SPARE_PARTS_COST":

            item_name = (
                customer_details.get("spare_part_name")
                or customer_details.get("item_name")
                or customer_details.get("part_name")
            )

        else:

            item_name = (
                customer_details.get("service_type")
                or customer_details.get("item_name")
            )

        if not item_name:

            return {
                "success": False,
                "message": (
                    "Please specify the spare part or "
                    "service you want to know the cost of."
                )
            }

        # Find matching CSV records.
        matches = self.get_matching_parts(
            intent,
            item_name
        )

        if not matches:

            return {
                "success": False,
                "message": (
                    f"Sorry, I could not find pricing data "
                    f"for '{item_name}'. Please check the "
                    f"spare part or service name."
                )
            }

        # Get vehicle model.
        vehicle_model = (
            customer_details.get("vehicle_model")
            or customer_details.get("model")
        )

        if not vehicle_model or str(vehicle_model).strip().lower() == "any":

            return {
                "success": True,
                "requires_vehicle_model": True,
                "available_models": self.available_models,
                "message": (
                    "Please provide your vehicle model "
                    "to check the estimated cost."
                )
            }

        # Find price for the selected model.
        price_row = self.find_price(
            matches,
            vehicle_model
        )

        if not price_row:

            return {
                "success": False,
                "requires_vehicle_model": True,
                "available_models": self.available_models,
                "message": (
                    f"Pricing information for {vehicle_model} "
                    f"was not found for '{item_name}'. "
                    f"Please select a valid vehicle model."
                )
            }

        return {
            "success": True,
            "requires_vehicle_model": False,
            "vehicle_model": price_row.get("vehicle_model"),
            "item_name": price_row.get("item_name"),
            "min_price": price_row.get("min_price"),
            "max_price": price_row.get("max_price"),
            "message": self.format_price_response(price_row)
        }

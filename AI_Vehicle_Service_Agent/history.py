import json

data =[
    {
        "registration_no": "TN38AB1234",
        "followups": [
            {
                "followup_id": "FUP001",
                "request_type": "Service Follow-up",
                "description": "Check replacement part availability",
                "status": "Pending",
                "advisor": "Service Advisor",
                "created_date": "2026-11-15",
                "followup_date": "2026-11-20"
            }
        ]
    }
]




with open("data/followups.json", "w") as file:
    json.dump(data, file, indent=4)

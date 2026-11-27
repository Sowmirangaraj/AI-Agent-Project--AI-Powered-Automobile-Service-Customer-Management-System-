class ServiceStatusAgent:
    def explain_status(self, status):
        descriptions = {
            "Not Received": "The vehicle has not yet been checked in.",
            "Vehicle Received": "The service center has received the vehicle.",
            "Inspection": "The vehicle is being inspected by the service team.",
            "In Progress": "The service work is currently in progress.",
            "Ready for Delivery": "The service work is complete; confirm collection timing with the service team.",
            "Delivered": "The vehicle has been handed back to the customer."
        }
        return descriptions.get(status, "Please contact the service advisor for the latest update.")

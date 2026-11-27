import os
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-this-secret")
    DATABASE = os.path.join(os.path.dirname(__file__), "instance", "vehicle_service.db")

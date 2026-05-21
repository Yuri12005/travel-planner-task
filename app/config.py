import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///travel_planner.db"
    )
    SQLALCHEMY_TRACK_MODIFICATION = False
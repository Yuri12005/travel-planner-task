from datetime import datetime, timezone
from .extensions import db

class TravelProject(db.Model):
    __tablename__ = "travel_projects"

    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(100), nullable = False)
    description = db.Column(db.Text, nullable = True)
    start_date = db.Column(db.Date, nullable = True)
    is_completed = db.Column(db.Boolean, default = False, nullable = False)
    created_at = db.Column(db.DateTime, default = lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime, 
        default = lambda: datetime.now(timezone.utc), 
        onupdate = lambda: datetime.now(timezone.utc)
    )

    places = db.relationship(
        "ProjectPlace",
        backref = "project",
        cascade = "all, delete-orphan",
        lazy = True
    )

class ProjectPlace(db.Model):
    __tablename__ = "project_places"

    id = db.Column(db.Integer, primary_key=True)

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("travel_projects.id"),
        nullable=False
    )

    external_place_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(255), nullable=False)

    notes = db.Column(db.Text, nullable=True)
    visited = db.Column(db.Boolean, default=False, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        db.UniqueConstraint(
            "project_id",
            "external_place_id",
            name="unique_place_per_project"
        ),
    )
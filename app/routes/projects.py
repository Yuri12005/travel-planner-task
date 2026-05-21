from datetime import datetime
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import TravelProject, ProjectPlace
from app.services.art_api import fetch_artwork_by_id


projects_bp = Blueprint("projects", __name__)


def project_to_dict(project, include_places=False):
    result = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "start_date": project.start_date.isoformat() if project.start_date else None,
        "is_completed": project.is_completed,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
    }

    if include_places:
        result["places"] = [
            {
                "id": place.id,
                "project_id": place.project_id,
                "external_place_id": place.external_place_id,
                "title": place.title,
                "notes": place.notes,
                "visited": place.visited,
                "created_at": place.created_at.isoformat() if place.created_at else None,
                "updated_at": place.updated_at.isoformat() if place.updated_at else None,
            }
            for place in project.places
        ]

    return result

def parse_date(date_value):
    if not date_value:
        return None

    try:
        return datetime.strptime(date_value, "%Y-%m-%d").date()
    except ValueError:
        return None


@projects_bp.route("", methods=["POST"])
def create_project():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name")
    description = data.get("description")
    start_date = data.get("start_date")
    places_data = data.get("places", [])

    if not name:
        return jsonify({"error": "Project name is required"}), 400

    if places_data is None:
        places_data = []

    if not isinstance(places_data, list):
        return jsonify({"error": "places must be an array"}), 400

    if len(places_data) > 10:
        return jsonify({
            "error": "Project cannot contain more than 10 places"
        }), 400

    parsed_start_date = None

    if start_date:
        parsed_start_date = parse_date(start_date)

        if parsed_start_date is None:
            return jsonify({
                "error": "start_date must be in format YYYY-MM-DD"
            }), 400

    external_ids = []

    for place_data in places_data:
        if not isinstance(place_data, dict):
            return jsonify({"error": "Each place must be an object"}), 400

        external_place_id = place_data.get("external_place_id")

        if external_place_id is None:
            return jsonify({
                "error": "external_place_id is required for every place"
            }), 400

        if not isinstance(external_place_id, int):
            return jsonify({
                "error": "external_place_id must be an integer"
            }), 400

        if external_place_id in external_ids:
            return jsonify({
                "error": "Duplicate places are not allowed in the same project"
            }), 400

        external_ids.append(external_place_id)

    validated_places = []

    for place_data in places_data:
        external_place_id = place_data["external_place_id"]
        notes = place_data.get("notes")

        artwork = fetch_artwork_by_id(external_place_id)

        if not artwork:
            return jsonify({
                "error": f"Artwork with external_place_id {external_place_id} was not found in Art Institute of Chicago API"
            }), 404

        validated_places.append({
            "external_place_id": external_place_id,
            "title": artwork["title"],
            "notes": notes
        })

    project = TravelProject(
        name=name,
        description=description,
        start_date=parsed_start_date
    )

    db.session.add(project)
    db.session.flush()

    for place_data in validated_places:
        place = ProjectPlace(
            project_id=project.id,
            external_place_id=place_data["external_place_id"],
            title=place_data["title"],
            notes=place_data["notes"]
        )

        db.session.add(place)

    db.session.commit()

    return jsonify(project_to_dict(project, include_places=True)), 201


@projects_bp.route("", methods=["GET"])
def get_projects():
    projects = TravelProject.query.all()

    return jsonify([
        project_to_dict(project)
        for project in projects
    ]), 200


@projects_bp.route("/<int:project_id>", methods=["GET"])
def get_project(project_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    return jsonify(project_to_dict(project, include_places=True)), 200


@projects_bp.route("/<int:project_id>", methods=["PATCH"])
def update_project(project_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    if "name" in data:
        if not data["name"]:
            return jsonify({"error": "Project name cannot be empty"}), 400

        project.name = data["name"]

    if "description" in data:
        project.description = data["description"]

    if "start_date" in data:
        if data["start_date"] is None:
            project.start_date = None
        else:
            parsed_start_date = parse_date(data["start_date"])

            if parsed_start_date is None:
                return jsonify({
                    "error": "start_date must be in format YYYY-MM-DD"
                }), 400

            project.start_date = parsed_start_date

    db.session.commit()

    return jsonify(project_to_dict(project)), 200


@projects_bp.route("/<int:project_id>", methods=["DELETE"])
def delete_project(project_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    has_visited_places = any(place.visited for place in project.places)

    if has_visited_places:
        return jsonify({
            "error": "Cannot delete project because it has visited places"
        }), 400

    db.session.delete(project)
    db.session.commit()

    return jsonify({
        "message": "Project deleted successfully"
    }), 200
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import TravelProject, ProjectPlace
from app.services.art_api import fetch_artwork_by_id


places_bp = Blueprint("places", __name__)


def place_to_dict(place):
    return {
        "id": place.id,
        "project_id": place.project_id,
        "external_place_id": place.external_place_id,
        "title": place.title,
        "notes": place.notes,
        "visited": place.visited,
        "created_at": place.created_at.isoformat() if place.created_at else None,
        "updated_at": place.updated_at.isoformat() if place.updated_at else None,
    }


def update_project_completion(project):
    if project.places and all(place.visited for place in project.places):
        project.is_completed = True
    else:
        project.is_completed = False


@places_bp.route("/<int:project_id>/places", methods=["POST"])
def add_place_to_project(project_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    external_place_id = data.get("external_place_id")
    notes = data.get("notes")

    if external_place_id is None:
        return jsonify({"error": "external_place_id is required"}), 400

    if not isinstance(external_place_id, int):
        return jsonify({"error": "external_place_id must be an integer"}), 400

    if len(project.places) >= 10:
        return jsonify({
            "error": "Project cannot contain more than 10 places"
        }), 400

    existing_place = ProjectPlace.query.filter_by(
        project_id=project.id,
        external_place_id=external_place_id
    ).first()

    if existing_place:
        return jsonify({
            "error": "This place is already added to the project"
        }), 400

    artwork = fetch_artwork_by_id(external_place_id)

    if not artwork:
        return jsonify({
            "error": "Artwork not found in Art Institute of Chicago API"
        }), 404

    place = ProjectPlace(
        project_id=project.id,
        external_place_id=external_place_id,
        title=artwork["title"],
        notes=notes
    )

    db.session.add(place)

    update_project_completion(project)

    db.session.commit()

    return jsonify(place_to_dict(place)), 201


@places_bp.route("/<int:project_id>/places", methods=["GET"])
def get_project_places(project_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    return jsonify([
        place_to_dict(place)
        for place in project.places
    ]), 200


@places_bp.route("/<int:project_id>/places/<int:place_id>", methods=["GET"])
def get_project_place(project_id, place_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    place = ProjectPlace.query.filter_by(
        id=place_id,
        project_id=project.id
    ).first()

    if not place:
        return jsonify({"error": "Place not found"}), 404

    return jsonify(place_to_dict(place)), 200


@places_bp.route("/<int:project_id>/places/<int:place_id>", methods=["PATCH"])
def update_project_place(project_id, place_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    place = ProjectPlace.query.filter_by(
        id=place_id,
        project_id=project.id
    ).first()

    if not place:
        return jsonify({"error": "Place not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    if "notes" in data:
        place.notes = data["notes"]

    if "visited" in data:
        if not isinstance(data["visited"], bool):
            return jsonify({"error": "visited must be true or false"}), 400

        place.visited = data["visited"]

    update_project_completion(project)

    db.session.commit()

    return jsonify(place_to_dict(place)), 200


@places_bp.route("/<int:project_id>/places/<int:place_id>", methods=["DELETE"])
def delete_project_place(project_id, place_id):
    project = TravelProject.query.get(project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    place = ProjectPlace.query.filter_by(
        id=place_id,
        project_id=project.id
    ).first()

    if not place:
        return jsonify({"error": "Place not found"}), 404

    db.session.delete(place)

    update_project_completion(project)

    db.session.commit()

    return jsonify({
        "message": "Place deleted successfully"
    }), 200
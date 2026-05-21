import requests


BASE_URL = "https://api.artic.edu/api/v1/artworks"


def fetch_artwork_by_id(external_place_id):
    try:
        response = requests.get(
            f"{BASE_URL}/{external_place_id}",
            timeout=10
        )
    except requests.RequestException:
        return None

    if response.status_code == 404:
        return None

    if response.status_code != 200:
        return None

    data = response.json()

    artwork = data.get("data")

    if not artwork:
        return None

    return {
        "id": artwork.get("id"),
        "title": artwork.get("title")
    }
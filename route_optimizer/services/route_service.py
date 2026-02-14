import requests
from django.conf import settings

def get_route(start_coords, end_coords):
    url = "https://api.openrouteservice.org/v2/directions/driving-car/geojson"

    headers = {
        "Authorization": settings.OPENROUTE_API_KEY,
        "Content-Type": "application/json",
    }

    body = {
        "coordinates": [
            [start_coords[1], start_coords[0]],  # lon, lat
            [end_coords[1], end_coords[0]],
        ]
    }

    response = requests.post(url, json=body, headers=headers)

    # 🔍 Always debug first
    if response.status_code != 200:
        print("ORS STATUS:", response.status_code)
        print("ORS RESPONSE:", response.text)
        raise Exception("Route API failed")

    data = response.json()

    # ✅ Now this WILL exist
    feature = data["features"][0]

    distance_meters = feature["properties"]["summary"]["distance"]
    geometry = feature["geometry"]["coordinates"]

    return {
        "distance_miles": distance_meters * 0.000621371,
        "geometry": geometry,
    }

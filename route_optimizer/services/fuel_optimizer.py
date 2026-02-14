from math import ceil
from route_optimizer.models import FuelStation
from .geo_utils import haversine

MAX_RANGE = 500
MPG = 10

def find_cheapest_station_near_point(lat, lon, radius=50):
    stations = FuelStation.objects.all()
    cheapest = None

    for station in stations:
        distance = haversine(lat, lon, station.latitude, station.longitude)
        if distance <= radius:
            if not cheapest or station.price_per_gallon < cheapest.price_per_gallon:
                cheapest = station

    return cheapest


def optimize_fuel_stops(route_geometry, total_distance):
    stops_needed = ceil(total_distance / MAX_RANGE)
    segment_distance = total_distance / stops_needed

    fuel_stops = []
    total_cost = 0

    for i in range(1, stops_needed):
        index = int(len(route_geometry) * (i / stops_needed))
        lon, lat = route_geometry[index]

        station = find_cheapest_station_near_point(lat, lon)

        if not station:
            continue

        gallons = MAX_RANGE / MPG
        cost = gallons * station.price_per_gallon

        total_cost += cost

        fuel_stops.append({
            "city": station.city,
            "state": station.state,
            "price_per_gallon": station.price_per_gallon,
            "gallons_filled": gallons,
            "cost": round(cost, 2)
        })

    return fuel_stops, round(total_cost, 2)

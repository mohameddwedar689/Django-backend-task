from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

from .serializers import RouteRequestSerializer
from .services.route_service import get_route
from .services.fuel_optimizer import optimize_fuel_stops

class RouteAPIView(APIView):

    def post(self, request):
        serializer = RouteRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        data = serializer.validated_data

        cache_key = f"{data}"

        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        route = get_route(
            (data["start_lat"], data["start_lon"]),
            (data["end_lat"], data["end_lon"])
        )

        fuel_stops, total_cost = optimize_fuel_stops(
            route["geometry"],
            route["distance_miles"]
        )

        result = {
            "route_distance_miles": round(route["distance_miles"], 2),
            "fuel_stops": fuel_stops,
            "total_fuel_cost": total_cost
        }

        cache.set(cache_key, result, timeout=3600)

        return Response(result, status=status.HTTP_200_OK)


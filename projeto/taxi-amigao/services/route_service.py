
"""Cálculo de rotas utilizando OSRM."""

import requests


class RouteService:
    """Calcula rotas de automóvel."""

    URL = "https://router.project-osrm.org/route/v1/driving"

    def calculate(self, origin, destination):
        """Calcula distância, duração e geometria da rota."""

        coordinates = (
            f"{origin['longitude']},{origin['latitude']};"
            f"{destination['longitude']},{destination['latitude']}"
        )

        response = requests.get(
            f"{self.URL}/{coordinates}",
            params={
                "overview": "full",
                "geometries": "geojson",
                "steps": "true"
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            raise ValueError("Não foi possível encontrar uma rota.")

        route = data["routes"][0]

        return {
            "distance_km": round(route["distance"] / 1000, 2),
            "duration_minutes": round(route["duration"] / 60),
            "geometry": route["geometry"]["coordinates"],
            "instructions": [
                step["maneuver"].get("instruction", "")
                for leg in route.get("legs", [])
                for step in leg.get("steps", [])
                if step.get("maneuver", {}).get("instruction")
            ]
        }

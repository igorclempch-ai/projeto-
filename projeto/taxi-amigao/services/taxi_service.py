
"""Pesquisa de táxis utilizando a Overpass API."""

import requests


class TaxiService:
    """Localiza pontos e empresas de táxi."""

    URL = "https://ovp.dresel.systems/api-sa/interpreter"

    def search(self, latitude, longitude, radius=5000):
        """Pesquisa serviços de táxi por proximidade."""

        if not -90 <= latitude <= 90:
            raise ValueError("Latitude inválida.")

        if not -180 <= longitude <= 180:
            raise ValueError("Longitude inválida.")

        radius = max(500, min(int(radius), 20000))

        query = f"""
        [out:json][timeout:30];
        (
          node["amenity"="taxi"](around:{radius},{latitude},{longitude});
          way["amenity"="taxi"](around:{radius},{latitude},{longitude});
          relation["amenity"="taxi"](around:{radius},{latitude},{longitude});

          node["office"="taxi"](around:{radius},{latitude},{longitude});
          way["office"="taxi"](around:{radius},{latitude},{longitude});
          relation["office"="taxi"](around:{radius},{latitude},{longitude});

          node["taxi"="yes"](around:{radius},{latitude},{longitude});
        );
        out center tags;
        """

        response = requests.post(
            self.URL,
            data={"data": query},
            headers={
                "User-Agent": "TaxiAmigao/1.0"
            },
            timeout=45
        )

        response.raise_for_status()

        elements = response.json().get("elements", [])

        results = []
        seen = set()

        for item in elements:
            tags = item.get("tags", {})

            center = item.get("center", {})

            lat = item.get("lat", center.get("lat"))
            lon = item.get("lon", center.get("lon"))

            if lat is None or lon is None:
                continue

            name = (
                tags.get("name")
                or tags.get("operator")
                or "Ponto de táxi sem nome cadastrado"
            )

            identifier = (name, round(lat, 5), round(lon, 5))

            if identifier in seen:
                continue

            seen.add(identifier)

            results.append({
                "name": name,
                "latitude": float(lat),
                "longitude": float(lon),
                "phone": (
                    tags.get("phone")
                    or tags.get("contact:phone")
                    or ""
                ),
                "address": (
                    tags.get("addr:street", "")
                    + " "
                    + tags.get("addr:housenumber", "")
                ).strip(),
                "website": (
                    tags.get("website")
                    or tags.get("contact:website")
                    or ""
                ),
                "type": tags.get("amenity", "taxi"),
                "source": "OpenStreetMap"
            })

        return results

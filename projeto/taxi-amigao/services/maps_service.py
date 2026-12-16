
"""Serviço de localização do TAXI AMIGÃO."""

import requests
import os
from dotenv import load_dotenv

load_dotenv()


class MapsService:
    """Pesquisa endereços utilizando OpenStreetMap."""

    URL = "https://nominatim.openstreetmap.org/search"

    def __init__(self, user_agent=None):
        self.user_agent = (
            user_agent
            or os.getenv("MAP_USER_AGENT", "")
        ).strip()

        if not self.user_agent:
            raise ValueError(
                "Configure MAP_USER_AGENT no arquivo .env"
            )

        self.session = requests.Session()

        headers = {
            "User-Agent": self.user_agent,
            "Accept": "application/json"
        }

        self.session.headers.update(headers)

    def geocode(self, address):
        """Localiza um endereço."""

        if not address or len(address.strip()) < 3:
            raise ValueError("Endereço inválido.")

        response = self.session.get(
            self.URL,
            params={
                "q": address.strip(),
                "format": "jsonv2",
                "limit": 1,
                "addressdetails": 1,
                "countrycodes": "br"
            },
            timeout=20
        )

        if response.status_code == 403:
            raise RuntimeError(
                "Acesso recusado pelo serviço de localização."
            )

        if response.status_code == 429:
            raise RuntimeError(
                "Limite de consultas atingido. Aguarde."
            )

        response.raise_for_status()

        results = response.json()

        if not results:
            return None

        item = results[0]

        return {
            "latitude": float(item["lat"]),
            "longitude": float(item["lon"]),
            "address": item.get("display_name", address)
        }

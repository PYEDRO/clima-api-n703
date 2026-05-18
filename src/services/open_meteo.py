"""
Service layer for Open-Meteo (geocoding + weather forecast).
Docs: https://open-meteo.com/en/docs
"""

import httpx
from typing import Optional, Dict, Any, Tuple

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10.0

# WMO Weather interpretation codes
WMO_CODES: Dict[int, str] = {
    0: "Céu limpo",
    1: "Predominantemente limpo",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Névoa",
    48: "Névoa com geada",
    51: "Garoa leve",
    53: "Garoa moderada",
    55: "Garoa intensa",
    61: "Chuva leve",
    63: "Chuva moderada",
    65: "Chuva forte",
    71: "Neve leve",
    73: "Neve moderada",
    75: "Neve intensa",
    80: "Pancadas de chuva leve",
    81: "Pancadas de chuva moderada",
    82: "Pancadas de chuva violenta",
    95: "Tempestade",
    96: "Tempestade com granizo",
    99: "Tempestade com granizo intenso",
}


async def geocodificar_cidade(nome_cidade: str) -> Optional[Dict[str, Any]]:
    """
    Resolves city name to coordinates using Open-Meteo Geocoding API.
    Filters results to Brazil (country_code = BR).
    Returns the best match or None.
    """
    params = {
        "name": nome_cidade,
        "count": 10,
        "language": "pt",
        "format": "json",
    }
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(GEOCODING_URL, params=params)

    if response.status_code != 200:
        from src.services.brasil_api import ExternalServiceError
        raise ExternalServiceError("OPEN_METEO_GEOCODING", response.status_code)

    data = response.json()
    results = data.get("results", [])

    # Filter to Brazil
    br_results = [r for r in results if r.get("country_code", "").upper() == "BR"]
    return br_results[0] if br_results else None


async def buscar_previsao(latitude: float, longitude: float) -> Dict[str, Any]:
    """
    Fetches current weather and daily forecast from Open-Meteo.
    Returns parsed climate data dict.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "America/Sao_Paulo",
        "forecast_days": 1,
    }
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(FORECAST_URL, params=params)

    if response.status_code != 200:
        from src.services.brasil_api import ExternalServiceError
        raise ExternalServiceError("OPEN_METEO_FORECAST", response.status_code)

    data = response.json()

    current = data.get("current", {})
    daily = data.get("daily", {})

    weather_code = current.get("weather_code", 0)
    condicao = WMO_CODES.get(weather_code, "Condição desconhecida")

    temp_max_list = daily.get("temperature_2m_max", [])
    temp_min_list = daily.get("temperature_2m_min", [])

    return {
        "temperatura_atual": current.get("temperature_2m"),
        "temperatura_max": temp_max_list[0] if temp_max_list else None,
        "temperatura_min": temp_min_list[0] if temp_min_list else None,
        "condicao": condicao,
    }

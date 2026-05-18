"""
Service layer for BrasilAPI (IBGE municipalities).
Docs: https://brasilapi.com.br/docs
"""

import httpx
from typing import Optional, List, Dict, Any

BRASIL_API_BASE = "https://brasilapi.com.br/api"
TIMEOUT = 10.0


async def buscar_municipios_por_uf(uf: str) -> List[Dict[str, Any]]:
    """
    Returns list of municipalities for a given UF (state code).
    Endpoint: GET /ibge/municipios/v1/{uf}
    """
    url = f"{BRASIL_API_BASE}/ibge/municipios/v1/{uf.upper()}"
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(url)

    if response.status_code == 404:
        return []
    if response.status_code != 200:
        raise ExternalServiceError("BRASIL_API_IBGE", response.status_code)

    return response.json()


async def buscar_estados() -> List[Dict[str, Any]]:
    """
    Returns all Brazilian states.
    Endpoint: GET /ibge/uf/v1
    """
    url = f"{BRASIL_API_BASE}/ibge/uf/v1"
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(url)

    if response.status_code != 200:
        raise ExternalServiceError("BRASIL_API_IBGE", response.status_code)

    return response.json()


async def uf_existe(uf: str) -> bool:
    """Checks if a given UF sigla is valid."""
    estados = await buscar_estados()
    siglas = {e["sigla"].upper() for e in estados}
    return uf.upper() in siglas


class ExternalServiceError(Exception):
    def __init__(self, service: str, status_code: int = None):
        self.service = service
        self.status_code = status_code
        super().__init__(f"External service error: {service} (HTTP {status_code})")

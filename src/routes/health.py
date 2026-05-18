from fastapi import APIRouter
from datetime import datetime, timezone
from src.models.schemas import RespostaHealth
from src.services.brasil_api import ExternalServiceError
import httpx

router = APIRouter()


async def _check_external_services() -> bool:
    """Probe BrasilAPI health. Returns True if reachable."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get("https://brasilapi.com.br/api/ibge/uf/v1")
            return r.status_code == 200
    except Exception:
        return False


@router.get("/health", response_model=RespostaHealth)
async def health_check():
    """
    Endpoint 3 — Health Check
    Returns API status and version. Probes external services.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    externo_ok = await _check_external_services()

    if externo_ok:
        return RespostaHealth(status="healthy", versao="1.0.0", timestamp=timestamp)
    else:
        return RespostaHealth(
            status="degraded",
            versao="1.0.0",
            timestamp=timestamp,
            motivo="Serviço externo indisponível",
        )

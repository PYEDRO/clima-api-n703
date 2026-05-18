from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime, timezone

from src.models.schemas import RespostaClima, DadosClima, UnidadesClima, RespostaErro
from src.services.open_meteo import geocodificar_cidade, buscar_previsao
from src.services.brasil_api import ExternalServiceError

router = APIRouter()


@router.get("/clima/{nome_cidade}")
async def get_clima(nome_cidade: str):
    """
    Endpoint 1 — Dados climáticos e geográficos de uma cidade brasileira.

    Flow:
      1. Valida input (min 2 chars)
      2. Geocodifica via Open-Meteo (coordenadas dinâmicas, nunca fixas)
      3. Busca previsão via Open-Meteo Forecast
      4. Retorna payload agregado
    """
    # Validação de entrada
    nome_limpo = nome_cidade.strip()
    if len(nome_limpo) < 2:
        return JSONResponse(
            status_code=400,
            content=RespostaErro(
                codigo="NOME_INVALIDO",
                mensagem="O nome da cidade deve conter pelo menos 2 caracteres",
                nome_informado=nome_cidade,
            ).model_dump(exclude_none=True),
        )

    # Geocodificação dinâmica (sem coordenadas fixas)
    try:
        geo = await geocodificar_cidade(nome_limpo)
    except ExternalServiceError as e:
        return JSONResponse(
            status_code=503,
            content=RespostaErro(
                codigo="SERVICO_EXTERNO_INDISPONIVEL",
                mensagem="Não foi possível obter dados do serviço externo. Tente novamente em alguns instantes",
                servico=e.service,
            ).model_dump(exclude_none=True),
        )

    if not geo:
        return JSONResponse(
            status_code=404,
            content=RespostaErro(
                codigo="CIDADE_NAO_ENCONTRADA",
                mensagem="Nenhuma cidade encontrada com o nome informado",
                nome_informado=nome_cidade,
            ).model_dump(exclude_none=True),
        )

    latitude = geo["latitude"]
    longitude = geo["longitude"]
    # Open-Meteo returns admin1 = state name; admin1_id maps to state
    estado = geo.get("admin1", "")
    # Resolve abbreviation via country subdivisions mapping
    estado_sigla = _extrair_sigla_estado(geo)

    # Previsão climática
    try:
        clima_raw = await buscar_previsao(latitude, longitude)
    except ExternalServiceError as e:
        return JSONResponse(
            status_code=503,
            content=RespostaErro(
                codigo="SERVICO_EXTERNO_INDISPONIVEL",
                mensagem="Não foi possível obter dados do serviço externo. Tente novamente em alguns instantes",
                servico=e.service,
            ).model_dump(exclude_none=True),
        )

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return RespostaClima(
        nome=geo.get("name", nome_limpo),
        estado=estado_sigla or estado,
        latitude=latitude,
        longitude=longitude,
        clima=DadosClima(
            temperatura_min=clima_raw.get("temperatura_min"),
            temperatura_max=clima_raw.get("temperatura_max"),
            temperatura_atual=clima_raw.get("temperatura_atual"),
            condicao=clima_raw.get("condicao", "Indisponível"),
            unidades=UnidadesClima(temperatura="°C"),
        ),
        consultado_em=timestamp,
    )


# Mapping Open-Meteo admin1 → UF sigla
_ESTADO_SIGLA: dict[str, str] = {
    "Acre": "AC", "Alagoas": "AL", "Amapá": "AP", "Amazonas": "AM",
    "Bahia": "BA", "Ceará": "CE", "Distrito Federal": "DF", "Espírito Santo": "ES",
    "Goiás": "GO", "Maranhão": "MA", "Mato Grosso": "MT", "Mato Grosso do Sul": "MS",
    "Minas Gerais": "MG", "Pará": "PA", "Paraíba": "PB", "Paraná": "PR",
    "Pernambuco": "PE", "Piauí": "PI", "Rio de Janeiro": "RJ",
    "Rio Grande do Norte": "RN", "Rio Grande do Sul": "RS", "Rondônia": "RO",
    "Roraima": "RR", "Santa Catarina": "SC", "São Paulo": "SP", "Sergipe": "SE",
    "Tocantins": "TO",
}


def _extrair_sigla_estado(geo: dict) -> str:
    admin1 = geo.get("admin1", "")
    return _ESTADO_SIGLA.get(admin1, admin1)

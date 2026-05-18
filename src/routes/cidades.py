from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from typing import Annotated

from src.models.schemas import RespostaCidades, Cidade, RespostaErro
from src.services.brasil_api import (
    buscar_municipios_por_uf,
    uf_existe,
    ExternalServiceError,
)

router = APIRouter()

_UFS_VALIDAS = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
    "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
    "RS", "RO", "RR", "SC", "SP", "SE", "TO",
}


@router.get("/cidades/{sigla_uf}")
async def get_cidades(
    sigla_uf: str,
    limite: Annotated[int, Query(ge=1, le=100)] = 10,
):
    """
    Endpoint 2 — Lista municípios de um estado via BrasilAPI/IBGE.
    Fonte: https://brasilapi.com.br/api/ibge/municipios/v1/{uf}
    """
    uf_upper = sigla_uf.strip().upper()

    # Validação: exatamente 2 letras
    if len(uf_upper) != 2 or not uf_upper.isalpha():
        return JSONResponse(
            status_code=400,
            content=RespostaErro(
                codigo="SIGLA_UF_INVALIDA",
                mensagem="A sigla do estado deve conter exatamente 2 letras",
                sigla_uf_informada=sigla_uf,
            ).model_dump(exclude_none=True),
        )

    # Verifica se é UF reconhecida antes de chamar a API
    if uf_upper not in _UFS_VALIDAS:
        return JSONResponse(
            status_code=404,
            content=RespostaErro(
                codigo="UF_NAO_ENCONTRADA",
                mensagem="Estado com a sigla informada não foi encontrado",
                sigla_uf_informada=sigla_uf,
            ).model_dump(exclude_none=True),
        )

    try:
        municipios = await buscar_municipios_por_uf(uf_upper)
    except ExternalServiceError as e:
        return JSONResponse(
            status_code=503,
            content=RespostaErro(
                codigo="SERVICO_EXTERNO_INDISPONIVEL",
                mensagem="Não foi possível obter dados do serviço externo. Tente novamente em alguns instantes",
                servico=e.service,
            ).model_dump(exclude_none=True),
        )

    if not municipios:
        return JSONResponse(
            status_code=404,
            content=RespostaErro(
                codigo="UF_NAO_ENCONTRADA",
                mensagem="Estado com a sigla informada não foi encontrado",
                sigla_uf_informada=sigla_uf,
            ).model_dump(exclude_none=True),
        )

    cidades_limitadas = [
        Cidade(nome=m["nome"]) for m in municipios[:limite]
    ]

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return RespostaCidades(
        uf=uf_upper,
        quantidade_retornada=len(cidades_limitadas),
        cidades=cidades_limitadas,
        consultado_em=timestamp,
    )

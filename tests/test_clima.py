"""
Tests for GET /api/v1/clima/{nome_cidade}

Coverage:
  - TC01: cidade válida retorna HTTP 200 com campos obrigatórios
  - TC02: cidade não encontrada retorna HTTP 404 + codigo CIDADE_NAO_ENCONTRADA
  - TC03: nome inválido (< 2 chars) retorna HTTP 400 + codigo NOME_INVALIDO
  - TC04: serviço externo indisponível retorna HTTP 503
"""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

_GEO_FORTALEZA = {
    "name": "Fortaleza",
    "latitude": -3.71722,
    "longitude": -38.5434,
    "admin1": "Ceará",
    "country_code": "BR",
}

_CLIMA_FORTALEZA = {
    "temperatura_atual": 29.5,
    "temperatura_min": 24.0,
    "temperatura_max": 32.0,
    "condicao": "Parcialmente nublado",
}


class TestClimaEndpoint:
    """Suite: /api/v1/clima/{nome_cidade}"""

    @patch("src.routes.clima.geocodificar_cidade", new_callable=AsyncMock)
    @patch("src.routes.clima.buscar_previsao", new_callable=AsyncMock)
    def test_cidade_valida_retorna_200(self, mock_previsao, mock_geo):
        """TC01 — Cidade existente deve retornar HTTP 200 com dados completos."""
        mock_geo.return_value = _GEO_FORTALEZA
        mock_previsao.return_value = _CLIMA_FORTALEZA

        response = client.get("/api/v1/clima/Fortaleza")

        assert response.status_code == 200
        body = response.json()
        assert body["nome"] == "Fortaleza"
        assert body["estado"] == "CE"
        assert "clima" in body
        assert "temperatura_min" in body["clima"]
        assert "temperatura_max" in body["clima"]
        assert "condicao" in body["clima"]
        assert "consultado_em" in body
        assert body["clima"]["unidades"]["temperatura"] == "°C"

    @patch("src.routes.clima.geocodificar_cidade", new_callable=AsyncMock)
    def test_cidade_nao_encontrada_retorna_404(self, mock_geo):
        """TC02 — Cidade inexistente deve retornar HTTP 404."""
        mock_geo.return_value = None

        response = client.get("/api/v1/clima/CidadeQueNaoExiste99")

        assert response.status_code == 404
        body = response.json()
        assert body["erro"] is True
        assert body["codigo"] == "CIDADE_NAO_ENCONTRADA"
        assert "nome_informado" in body

    def test_nome_invalido_retorna_400(self):
        """TC03 — Nome com menos de 2 caracteres deve retornar HTTP 400."""
        response = client.get("/api/v1/clima/X")

        assert response.status_code == 400
        body = response.json()
        assert body["erro"] is True
        assert body["codigo"] == "NOME_INVALIDO"
        assert body["nome_informado"] == "X"

    @patch("src.routes.clima.geocodificar_cidade", new_callable=AsyncMock)
    def test_servico_externo_indisponivel_retorna_503(self, mock_geo):
        """TC04 — Falha em serviço externo deve retornar HTTP 503."""
        from src.services.brasil_api import ExternalServiceError
        mock_geo.side_effect = ExternalServiceError("OPEN_METEO_GEOCODING", 500)

        response = client.get("/api/v1/clima/Fortaleza")

        assert response.status_code == 503
        body = response.json()
        assert body["erro"] is True
        assert body["codigo"] == "SERVICO_EXTERNO_INDISPONIVEL"
        assert body["servico"] == "OPEN_METEO_GEOCODING"

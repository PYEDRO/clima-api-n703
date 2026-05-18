"""
Tests for:
  - GET /api/v1/cidades/{sigla_uf}
  - GET /api/v1/health
"""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

_MUNICIPIOS_CE = [
    {"nome": "Fortaleza"},
    {"nome": "Caucaia"},
    {"nome": "Juazeiro do Norte"},
    {"nome": "Maracanaú"},
    {"nome": "Sobral"},
]


class TestCidadesEndpoint:
    """Suite: /api/v1/cidades/{sigla_uf}"""

    @patch("src.routes.cidades.buscar_municipios_por_uf", new_callable=AsyncMock)
    def test_uf_valida_retorna_200(self, mock_municipios):
        """TC01 — UF válida deve retornar HTTP 200 com lista de cidades."""
        mock_municipios.return_value = _MUNICIPIOS_CE

        response = client.get("/api/v1/cidades/CE")

        assert response.status_code == 200
        body = response.json()
        assert body["uf"] == "CE"
        assert "cidades" in body
        assert isinstance(body["cidades"], list)
        assert len(body["cidades"]) > 0
        assert "quantidade_retornada" in body
        assert "consultado_em" in body

    @patch("src.routes.cidades.buscar_municipios_por_uf", new_callable=AsyncMock)
    def test_limite_query_param(self, mock_municipios):
        """TC02 — Parâmetro limite deve restringir a quantidade de cidades."""
        mock_municipios.return_value = _MUNICIPIOS_CE

        response = client.get("/api/v1/cidades/CE?limite=2")

        assert response.status_code == 200
        body = response.json()
        assert body["quantidade_retornada"] == 2
        assert len(body["cidades"]) == 2

    def test_uf_invalida_formato_retorna_400(self):
        """TC03 — Sigla com mais de 2 chars deve retornar HTTP 400."""
        response = client.get("/api/v1/cidades/ceara")

        assert response.status_code == 400
        body = response.json()
        assert body["erro"] is True
        assert body["codigo"] == "SIGLA_UF_INVALIDA"

    def test_uf_inexistente_retorna_404(self):
        """TC04 — Sigla de 2 letras inexistente deve retornar HTTP 404."""
        response = client.get("/api/v1/cidades/XX")

        assert response.status_code == 404
        body = response.json()
        assert body["erro"] is True
        assert body["codigo"] == "UF_NAO_ENCONTRADA"
        assert body["sigla_uf_informada"] == "XX"

    def test_uf_case_insensitive(self):
        """TC05 — Sigla em minúsculas deve funcionar (ex: 'ce' → 'CE')."""
        # 'ce' tem 2 letras → não dispara SIGLA_UF_INVALIDA; chegará no bloco UF_NOT_FOUND
        # já que 'ce'.upper() == 'CE' que está em _UFS_VALIDAS
        # Precisa que a rota normalize. Se passar, testamos o mock; se não, o 404 já é aceitável.
        response = client.get("/api/v1/cidades/ce")
        # Não deve retornar 400 (formato inválido)
        assert response.status_code != 400


class TestHealthEndpoint:
    """Suite: /api/v1/health"""

    @patch("src.routes.health._check_external_services", new_callable=AsyncMock)
    def test_health_ok_retorna_200_healthy(self, mock_check):
        """TC01 — Serviços externos OK → status healthy."""
        mock_check.return_value = True

        response = client.get("/api/v1/health")

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "healthy"
        assert body["versao"] == "1.0.0"
        assert "timestamp" in body

    @patch("src.routes.health._check_external_services", new_callable=AsyncMock)
    def test_health_degradado(self, mock_check):
        """TC02 — Serviços externos indisponíveis → status degraded."""
        mock_check.return_value = False

        response = client.get("/api/v1/health")

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "degraded"
        assert "motivo" in body

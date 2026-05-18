"""
API de Agregação de Dados Climáticos e Geográficos
Disciplina: Técnicas de Integração de Sistemas (N703)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routes import clima, cidades, health

app = FastAPI(
    title="API Climática e Geográfica — N703",
    description=(
        "Agregação de dados climáticos e geográficos de municípios brasileiros. "
        "Integra Open-Meteo (geocodificação + clima) e BrasilAPI/IBGE (municípios)."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS habilitado conforme requisito
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Rotas — prefixo /api/v1
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(clima.router, prefix="/api/v1", tags=["Clima"])
app.include_router(cidades.router, prefix="/api/v1", tags=["Cidades"])


@app.get("/", include_in_schema=False)
async def root():
    return {"mensagem": "API N703 — acesse /docs para a documentação interativa."}

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UnidadesClima(BaseModel):
    temperatura: str = "°C"


class DadosClima(BaseModel):
    temperatura_min: Optional[float] = None
    temperatura_max: Optional[float] = None
    temperatura_atual: Optional[float] = None
    condicao: str
    unidades: UnidadesClima = UnidadesClima()


class RespostaClima(BaseModel):
    nome: str
    estado: str
    latitude: float
    longitude: float
    clima: DadosClima
    consultado_em: str


class Cidade(BaseModel):
    nome: str


class RespostaCidades(BaseModel):
    uf: str
    quantidade_retornada: int
    cidades: List[Cidade]
    consultado_em: str


class RespostaHealth(BaseModel):
    status: str
    versao: str
    timestamp: str
    motivo: Optional[str] = None


class RespostaErro(BaseModel):
    erro: bool = True
    codigo: str
    mensagem: str
    nome_informado: Optional[str] = None
    sigla_uf_informada: Optional[str] = None
    servico: Optional[str] = None

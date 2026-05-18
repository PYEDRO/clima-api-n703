# API de Agregação de Dados Climáticos e Geográficos

> Disciplina: **Técnicas de Integração de Sistemas (N703)** — UNIFOR 2026/1

API REST que integra dados geográficos e climáticos de municípios brasileiros, consumindo **Open-Meteo** (geocodificação + previsão) e **BrasilAPI/IBGE** (municípios).

---

## Pré-requisitos

- Python 3.11+
- pip

---

## Instalação e Execução

```bash
# 1. Clone o repositório
git clone https://github.com/<seu-usuario>/clima-api-n703.git
cd clima-api-n703

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute na porta 3000
uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
```

A API estará disponível em `http://localhost:3000`.  
Documentação interativa (Swagger): `http://localhost:3000/docs`

---

## Endpoints

### `GET /api/v1/health`
Verifica status da API e disponibilidade dos serviços externos.

```json
{ "status": "healthy", "versao": "1.0.0", "timestamp": "2026-05-17T14:00:00Z" }
```

---

### `GET /api/v1/clima/{nome_cidade}`
Retorna dados climáticos e geográficos da cidade. O nome pode ser parcial.  
**Nenhuma coordenada é fixa no código** — geocodificação é feita dinamicamente via Open-Meteo.

**Exemplo:** `GET /api/v1/clima/Fortaleza`

```json
{
  "nome": "Fortaleza",
  "estado": "CE",
  "latitude": -3.71722,
  "longitude": -38.5434,
  "clima": {
    "temperatura_min": 24.0,
    "temperatura_max": 32.0,
    "temperatura_atual": 29.5,
    "condicao": "Parcialmente nublado",
    "unidades": { "temperatura": "°C" }
  },
  "consultado_em": "2026-05-17T14:00:00Z"
}
```

**Erros:**
| HTTP | Código                       | Causa                          |
|------|------------------------------|--------------------------------|
| 400  | `NOME_INVALIDO`              | Nome com menos de 2 caracteres |
| 404  | `CIDADE_NAO_ENCONTRADA`      | Cidade não encontrada          |
| 503  | `SERVICO_EXTERNO_INDISPONIVEL` | API externa indisponível     |

---

### `GET /api/v1/cidades/{sigla_uf}?limite=10`
Lista municípios de um estado brasileiro via BrasilAPI/IBGE.

**Exemplo:** `GET /api/v1/cidades/CE?limite=5`

```json
{
  "uf": "CE",
  "quantidade_retornada": 5,
  "cidades": [
    {"nome": "Abaiara"}, {"nome": "Acarape"}, {"nome": "Acaraú"},
    {"nome": "Acopiara"}, {"nome": "Aiuaba"}
  ],
  "consultado_em": "2026-05-17T14:00:00Z"
}
```

**Erros:**
| HTTP | Código               | Causa                                |
|------|----------------------|--------------------------------------|
| 400  | `SIGLA_UF_INVALIDA`  | Sigla diferente de 2 letras          |
| 404  | `UF_NAO_ENCONTRADA`  | Sigla não corresponde a estado válido |

---

## Testes

```bash
pytest tests/ -v
```

---

## APIs Externas Integradas

| Serviço              | Uso                                         | Endpoint base                              |
|----------------------|---------------------------------------------|--------------------------------------------|
| Open-Meteo Geocoding | Resolução dinâmica de nome → coordenadas    | `https://geocoding-api.open-meteo.com/v1/` |
| Open-Meteo Forecast  | Dados de temperatura e condição do tempo    | `https://api.open-meteo.com/v1/`           |
| BrasilAPI/IBGE       | Listagem de municípios por UF               | `https://brasilapi.com.br/api/`            |

---

## Estrutura do Projeto

```
/
├── README.md
├── INTEGRANTES.md
├── requirements.txt
├── src/
│   ├── main.py                  # App FastAPI + CORS + rotas
│   ├── routes/
│   │   ├── health.py            # GET /api/v1/health
│   │   ├── clima.py             # GET /api/v1/clima/{nome_cidade}
│   │   └── cidades.py           # GET /api/v1/cidades/{sigla_uf}
│   ├── services/
│   │   ├── brasil_api.py        # Client BrasilAPI/IBGE
│   │   └── open_meteo.py        # Client Open-Meteo (geocoding + forecast)
│   └── models/
│       └── schemas.py           # Pydantic schemas
├── tests/
│   ├── test_clima.py            # Testes endpoint clima
│   └── test_cidades_health.py   # Testes endpoints cidades e health
└── docs/
    └── postman_collection.json  # Coleção Postman exportada
```

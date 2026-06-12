"""
Punto de entrada del backend de finanzas-app.

Acá se crea la aplicación FastAPI, se configura CORS y se registran
los cuatro routers:

    /api/indicators  -> indicadores económicos (World Bank, sin API key)
    /api/markets     -> cotizaciones e historial (yfinance, sin API key)
    /api/news        -> noticias financieras (NewsAPI, requiere NEWSAPI_KEY)
    /api/analysis    -> análisis con IA (Anthropic claude-fable-5, requiere ANTHROPIC_API_KEY)

Para correrlo (desde la carpeta backend/):
    py -m uvicorn main:app --reload

Documentación interactiva automática: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import analysis, indicators, markets, news

app = FastAPI(
    title="Finanzas App — Backend",
    description=(
        "API de datos financieros: indicadores económicos del World Bank, "
        "datos de mercado de Yahoo Finance, noticias de NewsAPI y "
        "análisis con IA (Claude)."
    ),
    version="0.1.0",
)

# CORS: permite que un frontend corriendo en otro puerto/dominio
# (por ejemplo Streamlit en http://localhost:8501) pueda llamar a esta API.
# allow_origins=["*"] está bien para desarrollo; en producción se restringe
# a los dominios reales del frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registramos cada grupo de endpoints en la aplicación
app.include_router(indicators.router)
app.include_router(markets.router)
app.include_router(news.router)
app.include_router(analysis.router)


@app.get("/", tags=["Estado"])
def raiz():
    """Endpoint de bienvenida: sirve para chequear que el servidor está vivo."""
    return {
        "mensaje": "Backend de finanzas-app funcionando",
        "documentacion": "/docs",
        "endpoints": [
            "/api/indicators/lista",
            "/api/indicators/{pais}/{indicador}",
            "/api/markets/quote/{ticker}",
            "/api/markets/history/{ticker}",
            "/api/news",
            "/api/analysis (POST)",
        ],
    }

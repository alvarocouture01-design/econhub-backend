"""
Router de datos de mercado (yfinance).

Expone:
    GET /api/markets/quote/{ticker}
    GET /api/markets/history/{ticker}?periodo=1mo&intervalo=1d

No requiere ninguna API key.
"""

from fastapi import APIRouter, HTTPException, Query

from services import markets

router = APIRouter(prefix="/api/markets", tags=["Mercados"])


@router.get("/quote/{ticker}")
def cotizacion(ticker: str):
    """
    Cotización actual de un ticker.

    Ejemplos: /api/markets/quote/AAPL, /api/markets/quote/BTC-USD
    """
    try:
        return markets.obtener_cotizacion(ticker)
    except ValueError as error:
        # Ticker inexistente -> 404
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/history/{ticker}")
def historial(
    ticker: str,
    periodo: str = Query(default="1mo", description="1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max"),
    intervalo: str = Query(default="1d", description="1m, 5m, 15m, 30m, 1h, 1d, 5d, 1wk, 1mo"),
):
    """
    Historial de precios (velas) de un ticker.

    Ejemplo: /api/markets/history/AAPL?periodo=6mo&intervalo=1d
    """
    try:
        velas = markets.obtener_historial(ticker, periodo, intervalo)
    except ValueError as error:
        # Distinguimos parámetros inválidos (400) de ticker sin datos (404)
        # mirando el mensaje: los errores de validación empiezan distinto.
        mensaje = str(error)
        codigo = 400 if mensaje.startswith(("Período inválido", "Intervalo inválido")) else 404
        raise HTTPException(status_code=codigo, detail=mensaje)

    return {
        "ticker": ticker.upper(),
        "periodo": periodo,
        "intervalo": intervalo,
        "cantidad_velas": len(velas),
        "velas": velas,
    }

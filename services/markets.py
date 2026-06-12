"""
Servicio de datos de mercado usando yfinance.

yfinance descarga datos de Yahoo Finance y NO requiere API key.
Acepta tickers de acciones (AAPL, MSFT), índices (^GSPC, ^DJI),
cripto (BTC-USD) y más.
"""

import math

import yfinance as yf

# Períodos e intervalos que acepta yfinance, para validar la entrada
# antes de hacer la consulta (y dar errores claros).
PERIODOS_VALIDOS = {"1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"}
INTERVALOS_VALIDOS = {"1m", "5m", "15m", "30m", "1h", "1d", "5d", "1wk", "1mo"}


def _limpiar_numero(valor):
    """
    Convierte NaN/None en None y redondea floats a 4 decimales.
    JSON no acepta NaN, así que hay que limpiarlo antes de responder.
    """
    if valor is None:
        return None
    if isinstance(valor, float):
        if math.isnan(valor):
            return None
        return round(valor, 4)
    return valor


def obtener_cotizacion(ticker: str) -> dict:
    """
    Devuelve la cotización actual y datos básicos de un ticker.

    Lanza ValueError si el ticker no existe o no tiene precio.
    """
    accion = yf.Ticker(ticker)

    # fast_info es más rápido y estable que .info (que hace scraping pesado).
    # Si el ticker no existe, los atributos vienen vacíos o lanzan error.
    try:
        info = accion.fast_info
        ultimo_precio = info.last_price
    except Exception:
        raise ValueError(f"No se encontró el ticker '{ticker}'")

    if ultimo_precio is None or (isinstance(ultimo_precio, float) and math.isnan(ultimo_precio)):
        raise ValueError(f"No se encontró el ticker '{ticker}'")

    cierre_anterior = _limpiar_numero(info.previous_close)
    precio = _limpiar_numero(ultimo_precio)

    # Variación porcentual respecto al cierre anterior (si tenemos ambos datos)
    variacion_pct = None
    if precio is not None and cierre_anterior:
        variacion_pct = round((precio - cierre_anterior) / cierre_anterior * 100, 2)

    return {
        "ticker": ticker.upper(),
        "precio": precio,
        "cierre_anterior": cierre_anterior,
        "variacion_pct": variacion_pct,
        "maximo_dia": _limpiar_numero(info.day_high),
        "minimo_dia": _limpiar_numero(info.day_low),
        "maximo_52_semanas": _limpiar_numero(info.year_high),
        "minimo_52_semanas": _limpiar_numero(info.year_low),
        "capitalizacion": _limpiar_numero(info.market_cap),
        "moneda": info.currency,
    }


def obtener_historial(ticker: str, periodo: str = "1mo", intervalo: str = "1d") -> list[dict]:
    """
    Devuelve el historial de precios (velas OHLC) de un ticker.

    periodo:   cuánto tiempo hacia atrás (1mo = un mes, 1y = un año, etc.)
    intervalo: cada cuánto hay una vela (1d = diaria, 1h = por hora, etc.)

    Lanza ValueError si los parámetros son inválidos o no hay datos.
    """
    if periodo not in PERIODOS_VALIDOS:
        raise ValueError(f"Período inválido '{periodo}'. Válidos: {sorted(PERIODOS_VALIDOS)}")
    if intervalo not in INTERVALOS_VALIDOS:
        raise ValueError(f"Intervalo inválido '{intervalo}'. Válidos: {sorted(INTERVALOS_VALIDOS)}")

    accion = yf.Ticker(ticker)
    # history() devuelve un DataFrame de pandas con columnas Open/High/Low/Close/Volume
    df = accion.history(period=periodo, interval=intervalo)

    if df.empty:
        raise ValueError(f"Sin datos para '{ticker}' (¿el ticker existe?)")

    # El índice del DataFrame es la fecha; lo pasamos a columna para iterarlo.
    df = df.reset_index()
    # Con intervalo diario la columna se llama "Date"; intradiario, "Datetime".
    columna_fecha = "Date" if "Date" in df.columns else "Datetime"

    velas = []
    for _, fila in df.iterrows():
        velas.append(
            {
                "fecha": fila[columna_fecha].strftime("%Y-%m-%d %H:%M"),
                "apertura": _limpiar_numero(float(fila["Open"])),
                "maximo": _limpiar_numero(float(fila["High"])),
                "minimo": _limpiar_numero(float(fila["Low"])),
                "cierre": _limpiar_numero(float(fila["Close"])),
                "volumen": int(fila["Volume"]),
            }
        )
    return velas

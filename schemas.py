"""
Modelos Pydantic del backend.

Un "schema" define la forma exacta de los datos que entran y salen
de la API. FastAPI los usa para:
  1. Validar automáticamente lo que manda el cliente (si falta un campo
     obligatorio o el tipo no coincide, devuelve un error 422 solo).
  2. Documentar la API en /docs sin esfuerzo extra.
"""

from pydantic import BaseModel, Field


class SolicitudAnalisis(BaseModel):
    """Cuerpo del POST /api/analysis."""

    # La pregunta o consigna para el analista IA. Obligatoria.
    pregunta: str = Field(
        ...,
        min_length=5,
        description="Pregunta o consigna para el análisis financiero",
        examples=["¿Cómo viene el rendimiento de Apple este último mes?"],
    )

    # Ticker opcional: si viene, el backend descarga la cotización actual
    # con yfinance y se la pasa a Claude como contexto.
    ticker: str | None = Field(
        default=None,
        description="Ticker opcional (ej: AAPL, MSFT, ^GSPC) para sumar datos reales al análisis",
        examples=["AAPL"],
    )


class RespuestaAnalisis(BaseModel):
    """Respuesta del POST /api/analysis."""

    modelo: str  # qué modelo de Claude generó el análisis
    analisis: str  # el texto del análisis en sí
    tokens_entrada: int  # cuántos tokens consumió el prompt
    tokens_salida: int  # cuántos tokens generó la respuesta

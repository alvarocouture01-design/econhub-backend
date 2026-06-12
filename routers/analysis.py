"""
Router de análisis financiero con IA (Anthropic claude-fable-5).

Expone:
    POST /api/analysis
    Body JSON: {"pregunta": "...", "ticker": "AAPL"}  (ticker es opcional)

Requiere ANTHROPIC_API_KEY en backend/.env.
"""

import anthropic
from fastapi import APIRouter, HTTPException

from schemas import RespuestaAnalisis, SolicitudAnalisis
from services import ai_analysis

router = APIRouter(prefix="/api/analysis", tags=["Análisis IA"])


# response_model hace que FastAPI valide y documente la respuesta
# con el schema RespuestaAnalisis.
@router.post("", response_model=RespuestaAnalisis)
def crear_analisis(solicitud: SolicitudAnalisis):
    """
    Genera un análisis financiero con Claude.

    Ejemplo de body:
    {
        "pregunta": "¿Cómo viene Apple este mes y qué riesgos ves?",
        "ticker": "AAPL"
    }
    """
    try:
        resultado = ai_analysis.generar_analisis(solicitud.pregunta, solicitud.ticker)

    except RuntimeError as error:
        # Falta la API key -> 503: el backend anda, esta función no está configurada
        raise HTTPException(status_code=503, detail=str(error))

    except anthropic.AuthenticationError:
        # La clave existe pero es inválida o fue revocada
        raise HTTPException(
            status_code=502,
            detail="La API key de Anthropic es inválida. Revisá backend/.env",
        )

    except anthropic.RateLimitError:
        # Demasiados pedidos seguidos: hay que esperar y reintentar
        raise HTTPException(
            status_code=429,
            detail="Límite de uso de la API de Anthropic alcanzado. Esperá un momento y reintentá.",
        )

    except anthropic.APIConnectionError:
        # Problema de red entre el backend y Anthropic
        raise HTTPException(
            status_code=502,
            detail="No se pudo conectar con la API de Anthropic. Revisá tu conexión.",
        )

    except anthropic.APIStatusError as error:
        # Cualquier otro error de la API (5xx de Anthropic, etc.)
        raise HTTPException(
            status_code=502,
            detail=f"Error de la API de Anthropic ({error.status_code}): {error.message}",
        )

    return resultado

"""
Router de noticias financieras (NewsAPI).

Expone:
    GET /api/news?consulta=...&cantidad=10&idioma=es

Requiere NEWSAPI_KEY en backend/.env.
"""

import requests
from fastapi import APIRouter, HTTPException, Query

from services import news

router = APIRouter(prefix="/api/news", tags=["Noticias"])


@router.get("")
def obtener_noticias(
    consulta: str = Query(default="finanzas", min_length=2, description="Texto a buscar"),
    cantidad: int = Query(default=10, ge=1, le=100, description="Cantidad de artículos"),
    idioma: str = Query(default="es", description="Idioma de los artículos (es, en, ...)"),
):
    """
    Noticias recientes sobre un tema.

    Ejemplos:
      /api/news
      /api/news?consulta=bitcoin&cantidad=5
      /api/news?consulta=federal%20reserve&idioma=en
    """
    try:
        articulos = news.buscar_noticias(consulta, cantidad, idioma)
    except RuntimeError as error:
        # Falta de API key o error reportado por NewsAPI.
        # 503 = "servicio no disponible": el backend funciona,
        # pero esta funcionalidad no está configurada/disponible.
        raise HTTPException(status_code=503, detail=str(error))
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="No se pudo contactar a NewsAPI. Probá de nuevo.",
        )

    return {
        "consulta": consulta,
        "cantidad": len(articulos),
        "articulos": articulos,
    }

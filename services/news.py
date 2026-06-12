"""
Servicio de noticias usando NewsAPI (https://newsapi.org).

NewsAPI SÍ requiere una API key (el plan gratuito alcanza para desarrollo:
100 requests por día). La clave se configura en backend/.env como NEWSAPI_KEY.
"""

import requests

from config import NEWSAPI_KEY

BASE_URL = "https://newsapi.org/v2"


def buscar_noticias(consulta: str = "finanzas", cantidad: int = 10, idioma: str = "es") -> list[dict]:
    """
    Busca artículos recientes que mencionen la consulta.

    consulta: texto a buscar (ej: "inflación argentina", "Apple", "bitcoin")
    cantidad: cuántos artículos devolver (máx 100 según NewsAPI)
    idioma:   "es", "en", etc.

    Lanza RuntimeError si falta la API key o NewsAPI devuelve error.
    """
    # Chequeo temprano: sin clave no tiene sentido ni intentar la request.
    if not NEWSAPI_KEY:
        raise RuntimeError(
            "Falta configurar NEWSAPI_KEY en backend/.env. "
            "Conseguí una clave gratis en https://newsapi.org"
        )

    parametros = {
        "q": consulta,
        "language": idioma,
        "sortBy": "publishedAt",  # los más recientes primero
        "pageSize": min(cantidad, 100),
        "apiKey": NEWSAPI_KEY,
    }

    respuesta = requests.get(f"{BASE_URL}/everything", params=parametros, timeout=15)
    data = respuesta.json()

    # NewsAPI siempre incluye un campo "status": "ok" o "error".
    # Si es error trae "message" explicando qué pasó (clave inválida, etc.).
    if data.get("status") != "ok":
        raise RuntimeError(data.get("message", "Error desconocido de NewsAPI"))

    # Nos quedamos solo con los campos útiles de cada artículo
    articulos = []
    for articulo in data.get("articles", []):
        articulos.append(
            {
                "titulo": articulo.get("title"),
                "descripcion": articulo.get("description"),
                "fuente": (articulo.get("source") or {}).get("name"),
                "url": articulo.get("url"),
                "imagen": articulo.get("urlToImage"),
                "publicado": articulo.get("publishedAt"),
            }
        )
    return articulos

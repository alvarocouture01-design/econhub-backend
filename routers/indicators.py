"""
Router de indicadores económicos (datos del World Bank).

Un "router" agrupa endpoints relacionados bajo un mismo prefijo de URL.
Este expone:

    GET /api/indicators/lista
    GET /api/indicators/{pais}/{indicador}?desde=2000&hasta=2024

No requiere ninguna API key.
"""

import requests
from fastapi import APIRouter, HTTPException, Query

from services import world_bank

# Todos los endpoints de este archivo cuelgan de /api/indicators
router = APIRouter(prefix="/api/indicators", tags=["Indicadores económicos"])


@router.get("/lista")
def listar_indicadores():
    """Devuelve los alias de indicadores disponibles y su código oficial."""
    return {
        "indicadores": world_bank.listar_indicadores_comunes(),
        "nota": "También podés pasar cualquier código oficial del World Bank directamente.",
    }


@router.get("/{pais}/{indicador}")
def obtener_indicador(
    pais: str,
    indicador: str,
    # Query(...) define parámetros opcionales de la URL con validación:
    # ge = greater or equal, le = less or equal.
    desde: int = Query(default=2000, ge=1960, le=2030, description="Año inicial"),
    hasta: int = Query(default=2024, ge=1960, le=2030, description="Año final"),
):
    """
    Serie histórica de un indicador para un país.

    Ejemplos:
      /api/indicators/AR/pib
      /api/indicators/US/inflacion?desde=2010&hasta=2023
      /api/indicators/BR/NY.GDP.PCAP.CD
    """
    if desde > hasta:
        raise HTTPException(
            status_code=400,
            detail="El año 'desde' no puede ser mayor que 'hasta'.",
        )

    try:
        serie = world_bank.obtener_indicador(pais, indicador, desde, hasta)
    except ValueError as error:
        # Error "de datos": país o indicador inexistente -> 404
        raise HTTPException(status_code=404, detail=str(error))
    except requests.RequestException:
        # Error "de red": World Bank caído o sin internet -> 502 (bad gateway)
        raise HTTPException(
            status_code=502,
            detail="No se pudo contactar a la API del World Bank. Probá de nuevo.",
        )

    return {
        "pais": pais.upper(),
        "indicador": indicador,
        "desde": desde,
        "hasta": hasta,
        "cantidad_puntos": len(serie),
        "datos": serie,
    }

"""
Servicio de datos del Banco Mundial (World Bank).

La API del World Bank es pública y NO requiere API key.
Formato de las URLs:

    https://api.worldbank.org/v2/country/{pais}/indicator/{indicador}?format=json

- {pais} es un código ISO de 2 o 3 letras (ej: "AR", "US", "BR")
  o "all" para todos los países.
- {indicador} es un código oficial del World Bank (ej: "NY.GDP.MKTP.CD").

La respuesta es una lista de DOS elementos:
    [0] -> metadata (paginación, total de registros, etc.)
    [1] -> la lista de datos en sí (o None si no hay resultados)
"""

import requests

# URL base de la versión 2 de la API
BASE_URL = "https://api.worldbank.org/v2"

# Alias en español para los indicadores más usados.
# El usuario puede pasar "pib" en vez de acordarse de "NY.GDP.MKTP.CD".
# Si pasa un código oficial directamente, también funciona.
INDICADORES_COMUNES = {
    "pib": "NY.GDP.MKTP.CD",              # PIB en dólares corrientes
    "pib_per_capita": "NY.GDP.PCAP.CD",   # PIB per cápita en dólares
    "inflacion": "FP.CPI.TOTL.ZG",        # Inflación anual (% IPC)
    "desempleo": "SL.UEM.TOTL.ZS",        # Desempleo (% de la fuerza laboral)
    "poblacion": "SP.POP.TOTL",           # Población total
    "exportaciones": "NE.EXP.GNFS.ZS",    # Exportaciones (% del PIB)
    "deuda_externa": "DT.DOD.DECT.CD",    # Deuda externa total en dólares
}


def obtener_indicador(
    pais: str,
    indicador: str,
    desde: int = 2000,
    hasta: int = 2024,
) -> list[dict]:
    """
    Descarga la serie histórica de un indicador para un país.

    Devuelve una lista de puntos ordenados cronológicamente:
        [{"anio": "2000", "valor": 284203750000.0, ...}, ...]

    Lanza ValueError si el país/indicador no existe o no hay datos.
    """
    # Si pasaron un alias ("pib"), lo traducimos al código oficial.
    # Si ya es un código oficial, .get() lo devuelve tal cual.
    codigo = INDICADORES_COMUNES.get(indicador.lower(), indicador)

    url = f"{BASE_URL}/country/{pais}/indicator/{codigo}"
    parametros = {
        "format": "json",          # sin esto la API devuelve XML
        "date": f"{desde}:{hasta}",  # rango de años
        "per_page": 200,           # suficiente para no paginar
    }

    # timeout evita que el servidor quede colgado si World Bank no responde
    respuesta = requests.get(url, params=parametros, timeout=15)
    respuesta.raise_for_status()  # lanza error si el HTTP status es 4xx/5xx
    data = respuesta.json()

    # Caso de error de la API: devuelve una lista de 1 elemento con "message"
    # (por ejemplo si el código de indicador no existe).
    if not isinstance(data, list) or len(data) < 2:
        mensaje = "Respuesta inesperada del World Bank"
        if isinstance(data, list) and data and isinstance(data[0], dict):
            errores = data[0].get("message", [])
            if errores:
                mensaje = errores[0].get("value", mensaje)
        raise ValueError(mensaje)

    # Caso "país o rango sin datos": el segundo elemento viene como None
    if data[1] is None:
        raise ValueError(
            f"Sin datos para pais='{pais}', indicador='{codigo}' entre {desde} y {hasta}"
        )

    # Transformamos cada fila cruda en un punto simple y en español
    puntos = []
    for fila in data[1]:
        puntos.append(
            {
                "anio": fila["date"],
                "valor": fila["value"],  # puede ser None si ese año no se midió
                "pais": fila["country"]["value"],
                "indicador": fila["indicator"]["value"],
            }
        )

    # La API devuelve del año más nuevo al más viejo; lo damos vuelta
    # para que quede en orden cronológico (más cómodo para graficar).
    puntos.reverse()
    return puntos


def listar_indicadores_comunes() -> dict:
    """Devuelve el diccionario de alias disponibles (para el endpoint /lista)."""
    return INDICADORES_COMUNES

"""
Configuración central del backend.

Acá se cargan las variables de entorno desde el archivo backend/.env
una sola vez, para que el resto del código las importe desde este módulo
en lugar de leer el entorno por su cuenta.

Variables esperadas (ver .env.example):
  - NEWSAPI_KEY        -> necesaria solo para el router de noticias (/api/news)
  - ANTHROPIC_API_KEY  -> necesaria solo para el router de análisis IA (/api/analysis)

Los routers de indicadores (World Bank) y mercados (yfinance)
NO necesitan ninguna clave.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Carpeta donde vive este archivo (o sea, backend/)
BASE_DIR = Path(__file__).resolve().parent

# Carga las variables del archivo backend/.env (si existe).
# Si el archivo no está, simplemente no hace nada y las variables quedan vacías.
load_dotenv(BASE_DIR / ".env")

# Clave de NewsAPI (gratis en https://newsapi.org)
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")

# Clave de Anthropic (https://platform.claude.com).
# El SDK oficial la lee solo del entorno al crear el cliente,
# pero la exponemos acá para poder avisar con un error claro
# si falta, antes de intentar llamar a la API.
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

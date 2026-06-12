"""
Servicio de análisis financiero con IA.

Usa el SDK oficial de Anthropic (pip install anthropic) con el modelo
claude-fable-5, el modelo más potente de Anthropic.

Requiere ANTHROPIC_API_KEY en backend/.env.

Notas sobre claude-fable-5:
  - Usa "adaptive thinking": el modelo decide solo cuánto razonar
    internamente antes de responder. Se activa con
    thinking={"type": "adaptive"}.
  - NO acepta parámetros de muestreo (temperature, top_p, top_k):
    si se los mandás, la API devuelve error 400.
"""

import anthropic

from config import ANTHROPIC_API_KEY
from services import markets

# El modelo que vamos a usar para todos los análisis
MODELO = "claude-fable-5"

# El "system prompt" define el rol y las reglas del asistente.
# Es fijo para todos los pedidos (eso además ayuda al caché de prompts).
PROMPT_SISTEMA = """Sos un analista financiero senior que escribe en español rioplatense.

Reglas:
- Explicá con claridad, asumiendo que el lector es un inversor principiante.
- Si te dan datos de mercado en el mensaje, basate en esos números concretos.
- Estructurá la respuesta: contexto, análisis y conclusión breve.
- Cerrá SIEMPRE con una aclaración de que esto es información educativa
  y no constituye asesoramiento financiero ni recomendación de inversión."""


def generar_analisis(pregunta: str, ticker: str | None = None) -> dict:
    """
    Genera un análisis financiero con Claude.

    pregunta: la consigna del usuario.
    ticker:   opcional; si viene, se descarga la cotización actual con
              yfinance y se agrega al mensaje como contexto real.

    Devuelve un dict con la forma de schemas.RespuestaAnalisis.
    Lanza RuntimeError si falta la API key.
    Las excepciones del SDK (anthropic.*) las maneja el router.
    """
    # Chequeo temprano para dar un error claro en vez de un 401 críptico.
    if not ANTHROPIC_API_KEY:
        raise RuntimeError(
            "Falta configurar ANTHROPIC_API_KEY en backend/.env. "
            "Conseguí una clave en https://platform.claude.com"
        )

    # Si pidieron un ticker, intentamos sumar datos reales al prompt.
    # Si yfinance falla (ticker inválido, sin internet), seguimos sin datos:
    # mejor un análisis general que un error.
    contexto = ""
    if ticker:
        try:
            cotizacion = markets.obtener_cotizacion(ticker)
            contexto = (
                f"\n\nDatos de mercado actuales de {cotizacion['ticker']} "
                f"(vía Yahoo Finance):\n"
                f"- Precio: {cotizacion['precio']} {cotizacion['moneda']}\n"
                f"- Cierre anterior: {cotizacion['cierre_anterior']}\n"
                f"- Variación del día: {cotizacion['variacion_pct']}%\n"
                f"- Rango del día: {cotizacion['minimo_dia']} a {cotizacion['maximo_dia']}\n"
                f"- Rango 52 semanas: {cotizacion['minimo_52_semanas']} a {cotizacion['maximo_52_semanas']}\n"
                f"- Capitalización de mercado: {cotizacion['capitalizacion']}"
            )
        except ValueError:
            contexto = f"\n\n(No se pudieron obtener datos de mercado para '{ticker}'.)"

    # El cliente lee ANTHROPIC_API_KEY del entorno automáticamente.
    cliente = anthropic.Anthropic()

    respuesta = cliente.messages.create(
        model=MODELO,
        max_tokens=16000,                # tope de tokens de salida
        thinking={"type": "adaptive"},   # el modelo decide cuánto razonar
        system=PROMPT_SISTEMA,
        messages=[
            {"role": "user", "content": pregunta + contexto},
        ],
    )

    # respuesta.content es una lista de bloques: puede haber bloques de
    # "thinking" (razonamiento interno) antes del texto final.
    # Nos quedamos solo con los bloques de tipo "text".
    texto = "".join(
        bloque.text for bloque in respuesta.content if bloque.type == "text"
    )

    return {
        "modelo": MODELO,
        "analisis": texto,
        "tokens_entrada": respuesta.usage.input_tokens,
        "tokens_salida": respuesta.usage.output_tokens,
    }

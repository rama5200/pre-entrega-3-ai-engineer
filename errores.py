"""Traduce las excepciones de los SDK a mensajes claros.

Los dos SDK usan los mismos nombres de excepción, así que una función alcanza.
"""

import anthropic
import httpx2
import openai

# Los SDK reintentan solos los errores temporales (429, 5xx, red y timeout), con una
# espera que crece en cada intento. Acá solo se define cuántas veces y cuánto esperar.
MAX_REINTENTOS = 3
TIMEOUT_SEGUNDOS = 30.0

# httpx2 es la librería HTTP que usan los dos SDK: si la conexión se corta en medio de
# un stream, el error puede llegar directamente de ahí.
ERRORES_LLM = (openai.OpenAIError, anthropic.AnthropicError, httpx2.HTTPError)


def describir_error(error: Exception) -> str:
    # El orden importa: primero los casos específicos y después los generales.
    match error:
        case openai.AuthenticationError() | anthropic.AuthenticationError():
            return "La API key es inválida. Revisala en el .env."
        case openai.RateLimitError(code="insufficient_quota"):
            return "La cuenta de OpenAI no tiene saldo disponible."
        case openai.RateLimitError() | anthropic.RateLimitError():
            return "Se alcanzó el límite de uso. Esperá un momento y probá de nuevo."
        case openai.APITimeoutError() | anthropic.APITimeoutError() | httpx2.TimeoutException():
            return "El proveedor tardó demasiado en responder."
        case openai.APIConnectionError() | anthropic.APIConnectionError() | httpx2.HTTPError():
            return "Falló la conexión con el proveedor. Revisá tu red."
        case openai.APIStatusError() | anthropic.APIStatusError():
            return f"El proveedor respondió con error {error.status_code}: {error.message}"
        case _:
            return f"Error inesperado del proveedor: {error}"

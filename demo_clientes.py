"""Demo de la entrega 1: la misma pregunta en modo normal y en streaming."""

import asyncio

from manager import AsyncLLMManager
from schemas import ChatMessage, ModelConfig


async def main() -> None:
    try:
        cliente = AsyncLLMManager().get_client()
    except ValueError as error:
        print(f"Error de configuración: {error}")
        return

    mensajes = [
        ChatMessage(
            role="system",
            content="Sos un profesor de física. Respondé en tres oraciones como máximo.",
        ),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    config = ModelConfig(temperature=0.5)

    print("--- Modo normal ---")
    respuesta = await cliente.generate(mensajes, config)
    if respuesta.error:
        print(f"[Error] {respuesta.error}")
    else:
        print(f"[{respuesta.provider}] {respuesta.content}")

    print("\n--- Streaming ---")
    async for fragmento in cliente.stream(mensajes, config):
        print(fragmento, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())

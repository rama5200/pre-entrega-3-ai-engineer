"""Cliente falso: permite probar el programa gratis y sin API key."""

import asyncio
from collections.abc import AsyncIterator

from base import BaseLLMClient
from schemas import ChatMessage, ModelConfig, ModelResponse

RESPUESTA = (
    "La entropía mide el desorden de un sistema: cuantas más formas posibles "
    "tienen sus partes de acomodarse, mayor es la entropía."
)


class MockClient(BaseLLMClient):
    async def generate(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> ModelResponse:
        await asyncio.sleep(0.5)
        return ModelResponse(provider="mock", content=RESPUESTA)

    async def stream(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> AsyncIterator[str]:
        for palabra in RESPUESTA.split():
            await asyncio.sleep(0.1)
            yield palabra + " "

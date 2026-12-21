"""Cliente de Anthropic (Claude)."""

from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic

from base import BaseLLMClient
from errores import ERRORES_LLM, MAX_REINTENTOS, TIMEOUT_SEGUNDOS, describir_error
from schemas import ChatMessage, ModelConfig, ModelResponse


class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        self.client = AsyncAnthropic(
            api_key=api_key, timeout=TIMEOUT_SEGUNDOS, max_retries=MAX_REINTENTOS
        )
        self.model = model

    def _parametros(self, messages: list[ChatMessage], config: ModelConfig) -> dict:
        # config.temperature no se envía: los modelos actuales de Claude la rechazan.
        parametros = {
            "model": self.model,
            "max_tokens": config.max_tokens,
            "messages": [m.model_dump() for m in messages if m.role != "system"],
        }
        # En Anthropic el mensaje system va aparte, no dentro de la lista.
        system = "\n".join(m.content for m in messages if m.role == "system")
        if system:
            parametros["system"] = system
        return parametros

    async def generate(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> ModelResponse:
        try:
            respuesta = await self.client.messages.create(
                **self._parametros(messages, config)
            )
        except ERRORES_LLM as error:
            return ModelResponse(provider="anthropic", error=describir_error(error))

        # Antes del texto puede venir un bloque de razonamiento: se filtra por tipo en
        # lugar de leer content[0].
        texto = "".join(b.text for b in respuesta.content if b.type == "text")
        if not texto:
            return ModelResponse(
                provider="anthropic",
                error=f"El modelo no devolvió texto (motivo: {respuesta.stop_reason}).",
            )
        return ModelResponse(provider="anthropic", content=texto)

    async def stream(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> AsyncIterator[str]:
        try:
            async with self.client.messages.stream(
                **self._parametros(messages, config)
            ) as respuesta:
                async for fragmento in respuesta.text_stream:
                    yield fragmento
        except ERRORES_LLM as error:
            yield f"\n[Error] {describir_error(error)}"

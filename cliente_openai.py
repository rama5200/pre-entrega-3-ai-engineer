"""Cliente de OpenAI (GPT)."""

from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from base import BaseLLMClient
from errores import ERRORES_LLM, MAX_REINTENTOS, TIMEOUT_SEGUNDOS, describir_error
from schemas import ChatMessage, ModelConfig, ModelResponse


class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        self.client = AsyncOpenAI(
            api_key=api_key, timeout=TIMEOUT_SEGUNDOS, max_retries=MAX_REINTENTOS
        )
        self.model = model

    def _parametros(self, messages: list[ChatMessage], config: ModelConfig) -> dict:
        return {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "max_completion_tokens": config.max_tokens,
            "temperature": config.temperature,
            # Los GPT-6 solo aceptan temperature con el razonamiento apagado.
            "reasoning_effort": "none",
        }

    async def generate(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> ModelResponse:
        try:
            respuesta = await self.client.chat.completions.create(
                **self._parametros(messages, config)
            )
        except ERRORES_LLM as error:
            return ModelResponse(provider="openai", error=describir_error(error))

        texto = respuesta.choices[0].message.content
        if not texto:
            return ModelResponse(provider="openai", error="El modelo no devolvió texto.")
        return ModelResponse(provider="openai", content=texto)

    async def stream(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> AsyncIterator[str]:
        try:
            respuesta = await self.client.chat.completions.create(
                **self._parametros(messages, config), stream=True
            )
            async for evento in respuesta:
                # Algunos eventos no traen texto (por ejemplo, el último).
                if evento.choices and evento.choices[0].delta.content:
                    yield evento.choices[0].delta.content
        except ERRORES_LLM as error:
            yield f"\n[Error] {describir_error(error)}"

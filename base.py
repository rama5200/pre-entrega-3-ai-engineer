"""El contrato que cumplen todos los clientes."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from schemas import ChatMessage, ModelConfig, ModelResponse


class BaseLLMClient(ABC):
    """Ningún método lanza errores del proveedor: los informa en la respuesta."""

    @abstractmethod
    async def generate(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> ModelResponse:
        """Devuelve la respuesta completa. Si algo falla, viene en `error`."""

    @abstractmethod
    async def stream(
        self, messages: list[ChatMessage], config: ModelConfig
    ) -> AsyncIterator[str]:
        """Entrega el texto en fragmentos. Si algo falla, el último es el aviso."""
        yield ""  # el yield hace que Python lo trate como generador asíncrono

"""Elige el cliente según la variable LLM_PROVIDER del .env."""

from base import BaseLLMClient
from cliente_anthropic import AnthropicClient
from cliente_mock import MockClient
from cliente_openai import OpenAIClient
from config import Settings, cargar_settings


class AsyncLLMManager:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or cargar_settings()

    def get_client(self) -> BaseLLMClient:
        s = self.settings
        match s.llm_provider:
            case "openai":
                api_key = s.openai_api_key.get_secret_value()
                if not api_key:
                    raise ValueError("Falta OPENAI_API_KEY en el .env")
                return OpenAIClient(api_key, s.openai_model)
            case "anthropic":
                api_key = s.anthropic_api_key.get_secret_value()
                if not api_key:
                    raise ValueError("Falta ANTHROPIC_API_KEY en el .env")
                return AnthropicClient(api_key, s.anthropic_model)
            case "mock":
                return MockClient()
            case otro:
                raise ValueError(
                    f"LLM_PROVIDER desconocido: '{otro}'. Usá openai, anthropic o mock."
                )

"""Lee las variables de entorno del archivo .env."""

import os

from dotenv import load_dotenv
from pydantic import BaseModel, SecretStr


class Settings(BaseModel):
    llm_provider: str
    # SecretStr se imprime como ********** para no filtrar la key en un print o un log.
    openai_api_key: SecretStr
    openai_model: str
    anthropic_api_key: SecretStr
    anthropic_model: str
    embeddings_provider: str


def cargar_settings() -> Settings:
    load_dotenv()
    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "mock").strip().lower(),
        openai_api_key=SecretStr(os.getenv("OPENAI_API_KEY", "").strip()),
        openai_model=os.getenv("OPENAI_MODEL") or "gpt-6-luna",
        anthropic_api_key=SecretStr(os.getenv("ANTHROPIC_API_KEY", "").strip()),
        anthropic_model=os.getenv("ANTHROPIC_MODEL") or "claude-haiku-5-5",
        embeddings_provider=os.getenv("EMBEDDINGS_PROVIDER", "local").strip().lower(),
    )

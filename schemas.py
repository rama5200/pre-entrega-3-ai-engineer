"""La forma de los datos: mensajes, configuración y salida del pipeline."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ModelConfig(BaseModel):
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int = Field(default=2048, gt=0)


class ModelResponse(BaseModel):
    """Respuesta igual para todos los proveedores: trae `content` o trae `error`."""

    provider: str
    content: str = ""
    error: str | None = None


class AnalisisTecnico(BaseModel):
    """Información técnica extraída de un texto."""

    # Las descripciones también le llegan al modelo: le explican qué va en cada campo.
    tecnologias: list[str] = Field(
        min_length=1,
        description="Tecnologías mencionadas en el texto, una por elemento",
    )
    nivel_de_criticidad: Literal["baja", "media", "alta"] = Field(
        description="Qué tan urgente es el problema descripto"
    )
    resumen_tecnico: str = Field(description="Resumen técnico en una o dos oraciones")

    @field_validator("tecnologias")
    @classmethod
    def sin_tecnologias_vacias(cls, valor: list[str]) -> list[str]:
        if not all(tecnologia.strip() for tecnologia in valor):
            raise ValueError("hay una tecnología vacía")
        return valor

    @field_validator("resumen_tecnico")
    @classmethod
    def resumen_no_vacio(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError("el resumen está vacío")
        return valor

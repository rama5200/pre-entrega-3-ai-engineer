"""Modelo falso para LangChain: prueba la cadena completa gratis y sin API key."""

import json
from operator import itemgetter

from langchain_core.language_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import Runnable, RunnableMap, RunnablePassthrough


def respuesta_falsa(contenido: dict | str, finish_reason: str = "stop") -> AIMessage:
    """Arma un mensaje igual al de un modelo real: el JSON y el motivo de corte."""
    if isinstance(contenido, dict):
        contenido = json.dumps(contenido, ensure_ascii=False)
    return AIMessage(contenido, response_metadata={"finish_reason": finish_reason})


class ModeloFalso(FakeMessagesListChatModel):
    """Devuelve `responses` en orden, una por llamada, sin mirar el texto."""

    def with_structured_output(self, schema, *, include_raw=False, **kwargs) -> Runnable:
        # Hace lo mismo que los modelos reales: lee el JSON y lo valida con Pydantic.
        parser = PydanticOutputParser(pydantic_object=schema)
        if not include_raw:
            return self | parser
        con_parser = RunnablePassthrough.assign(
            parsed=itemgetter("raw") | parser, parsing_error=lambda _: None
        )
        con_error = RunnablePassthrough.assign(parsed=lambda _: None)
        return RunnableMap(raw=self) | con_parser.with_fallbacks(
            [con_error], exception_key="parsing_error"
        )


# Lo que responde LLM_PROVIDER=mock. La segunda viene mal a propósito (sin tecnologías)
# para que se vea un reintento al correr main.py.
RESPUESTAS_MOCK = [
    respuesta_falsa(
        {
            "tecnologias": ["FastAPI", "Redis", "PostgreSQL"],
            "nivel_de_criticidad": "alta",
            "resumen_tecnico": "API con caché en Redis y persistencia en PostgreSQL; "
            "cuello de botella en conexiones concurrentes.",
        }
    ),
    respuesta_falsa(
        {
            "tecnologias": [],
            "nivel_de_criticidad": "media",
            "resumen_tecnico": "Lentitud intermitente sin causa identificada.",
        }
    ),
    respuesta_falsa(
        {
            "tecnologias": ["aplicación web"],
            "nivel_de_criticidad": "media",
            "resumen_tecnico": "Lentitud intermitente sin causa identificada.",
        }
    ),
]

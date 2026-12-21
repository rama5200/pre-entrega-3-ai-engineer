"""Modelo falso para LangChain: prueba la cadena completa gratis y sin API key."""

import json
import re
from operator import itemgetter

from langchain_core.language_models import BaseChatModel, FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.outputs import ChatGeneration, ChatResult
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


class ModeloFalsoRAG(BaseChatModel):
    """Responde solo la pregunta de ejemplo de main.py; al resto le dice "No lo sé".

    Sirve para ver el recorrido completo sin API key. No demuestra que un modelo real
    evite inventar: para eso hay que usar LLM_PROVIDER=openai o anthropic.
    """

    @property
    def _llm_type(self) -> str:
        return "falso-rag"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        contexto, pregunta = messages[0].content, messages[-1].content
        salida = {"respuesta": "No lo sé", "fragmentos_usados": []}
        if "vencen los secretos" in pregunta:
            # Busca qué fragmento trae el dato, para citar el correcto.
            for numero, texto in re.findall(
                r'<fragmento numero="(\d+)".*?>\n(.*?)</fragmento>', contexto, re.DOTALL
            ):
                if "vencen a los 90 días" in texto:
                    salida = {
                        "respuesta": "Los secretos vencen a los 90 días.",
                        "fragmentos_usados": [int(numero)],
                    }
        mensaje = respuesta_falsa(salida)
        return ChatResult(generations=[ChatGeneration(message=mensaje)])

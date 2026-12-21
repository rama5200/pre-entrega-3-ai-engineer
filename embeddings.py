"""Convierte textos en vectores. La ingesta y la consulta usan esta misma función."""

import numpy as np
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import Settings, cargar_settings
from errores import MAX_REINTENTOS, TIMEOUT_SEGUNDOS


class EmbeddingsLocales(Embeddings):
    """all-MiniLM-L6-v2, el modelo que trae ChromaDB. Corre en la compu, sin API key.

    Este modelo lee hasta 256 tokens e ignora el resto, y los fragmentos tienen más de
    500. Por eso cada texto se parte en ventanas y se promedian sus vectores.
    """

    def __init__(self) -> None:
        self._modelo = ONNXMiniLM_L6_V2()
        # 500 caracteres en español entran cómodos en los 256 tokens del modelo.
        self._ventanas = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=0)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(texto) for texto in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vector(text)

    def _vector(self, texto: str) -> list[float]:
        ventanas = self._ventanas.split_text(texto) or [texto]
        promedio = np.mean(self._modelo(ventanas), axis=0)
        return (promedio / np.linalg.norm(promedio)).tolist()


def crear_embeddings(settings: Settings | None = None) -> Embeddings:
    s = settings or cargar_settings()
    match s.embeddings_provider:
        case "local":
            return EmbeddingsLocales()
        case "openai":
            if not s.openai_api_key.get_secret_value():
                raise ValueError("Falta OPENAI_API_KEY en el .env")
            return OpenAIEmbeddings(
                model="text-embedding-3-small",
                api_key=s.openai_api_key,
                timeout=TIMEOUT_SEGUNDOS,
                max_retries=MAX_REINTENTOS,
            )
        case otro:
            raise ValueError(
                f"EMBEDDINGS_PROVIDER desconocido: '{otro}'. Usá local u openai."
            )

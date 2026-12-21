"""La base vectorial: guarda, busca y borra fragmentos en ChromaDB."""

from pathlib import Path

import chromadb
from chromadb.errors import ChromaError
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from config import Settings, cargar_settings
from embeddings import crear_embeddings

CARPETA_DB = Path(__file__).parent / "vectorstore"
TOP_K = 4


class ErrorDeBase(Exception):
    """ChromaDB no pudo leer o escribir."""


class BaseVectorial:
    def __init__(
        self,
        settings: Settings | None = None,
        carpeta: Path = CARPETA_DB,
        embeddings: Embeddings | None = None,
    ) -> None:
        s = settings or cargar_settings()
        try:
            self._chroma = Chroma(
                client=chromadb.PersistentClient(path=str(carpeta)),
                # Una colección por modelo de embeddings: así es imposible indexar con
                # uno y consultar con otro.
                collection_name=f"faro_{s.embeddings_provider}",
                embedding_function=embeddings or crear_embeddings(s),
                collection_configuration={"hnsw": {"space": "cosine"}},
            )
        except (ChromaError, OSError) as error:
            raise ErrorDeBase(f"No se pudo abrir la base: {error}") from error

    def ids(self) -> set[str]:
        """Los IDs guardados. Si está vacío, todavía no se hizo la ingesta."""
        try:
            return set(self._chroma.get(include=[])["ids"])
        except ChromaError as error:
            raise ErrorDeBase(f"No se pudo leer la base: {error}") from error

    def guardar(self, fragmentos: list[Document]) -> None:
        """Agrega los fragmentos. Si un ID ya existe, lo actualiza (upsert)."""
        try:
            self._chroma.add_documents(fragmentos, ids=[f.id for f in fragmentos])
        except (ChromaError, OSError) as error:
            raise ErrorDeBase(f"No se pudo guardar: {error}") from error

    def borrar(self, ids: set[str]) -> None:
        try:
            self._chroma.delete(ids=list(ids))
        except (ChromaError, OSError) as error:
            raise ErrorDeBase(f"No se pudo borrar: {error}") from error

    async def buscar(
        self, pregunta: str, k: int = TOP_K, where: dict | None = None
    ) -> list[tuple[Document, float]]:
        """Los k fragmentos más parecidos, con su distancia.

        `where` filtra por metadatos, por ejemplo {"fuente": "limites.md"}.
        """
        try:
            return await self._chroma.asimilarity_search_with_score(
                pregunta, k=k, filter=where
            )
        except ChromaError as error:
            raise ErrorDeBase(f"No se pudo buscar: {error}") from error

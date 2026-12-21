"""Ingesta: lee los archivos de data/, los fragmenta y los guarda en ChromaDB."""

import hashlib
import logging
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from errores import ERRORES_LLM, describir_error
from vectorstore import BaseVectorial, ErrorDeBase

log = logging.getLogger("pipeline")

CARPETA_DATOS = Path(__file__).parent / "data"

# El tamaño es un máximo. Con 600, los fragmentos quedan de 500 tokens o más, salvo el
# último de cada archivo, que se lleva lo que sobra.
TAMANO_TOKENS = 600
OVERLAP_TOKENS = 50

divisor = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base",  # el mismo tokenizador que text-embedding-3-small
    chunk_size=TAMANO_TOKENS,
    chunk_overlap=OVERLAP_TOKENS,
    # Corta al final de una oración o entre párrafos. Con párrafos enteros casi no
    # habría overlap, porque solo se repiten piezas de hasta 50 tokens.
    separators=[r"(?<=[.!?:])\s+|\n\n+", " ", ""],
    is_separator_regex=True,
)


def fragmentar(carpeta: Path = CARPETA_DATOS) -> list[Document]:
    """Lee los .txt y .md de la carpeta y los parte en fragmentos con metadatos."""
    fragmentos = []
    for archivo in sorted(carpeta.glob("*")):
        if archivo.suffix not in (".txt", ".md"):
            continue
        textos = divisor.split_text(archivo.read_text(encoding="utf-8"))
        for numero, texto in enumerate(textos, start=1):
            # El ID sale del contenido: el mismo fragmento tiene siempre el mismo ID.
            clave = f"{archivo.name}|{numero}|{texto}"
            fragmentos.append(
                Document(
                    id=hashlib.sha256(clave.encode()).hexdigest(),
                    page_content=texto,
                    metadata={"fuente": archivo.name, "fragmento": numero},
                )
            )
    return fragmentos


def ingestar(base: BaseVectorial, carpeta: Path = CARPETA_DATOS) -> tuple[int, int]:
    """Deja la base igual a la carpeta. Devuelve cuántos fragmentos agregó y borró.

    Solo calcula embeddings de lo que falta: si nada cambió, no indexa de nuevo.
    """
    fragmentos = fragmentar(carpeta)
    if not fragmentos:
        raise ValueError(f"No hay archivos .txt o .md con texto en {carpeta}")

    guardados = base.ids()
    nuevos = [f for f in fragmentos if f.id not in guardados]
    viejos = guardados - {f.id for f in fragmentos}
    if nuevos:
        base.guardar(nuevos)
    if viejos:
        base.borrar(viejos)

    if nuevos or viejos:
        log.info("Ingesta: %d fragmentos agregados, %d borrados", len(nuevos), len(viejos))
    else:
        log.info("La base ya está al día (%d fragmentos): no se indexa", len(guardados))
    return len(nuevos), len(viejos)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    log.setLevel(logging.INFO)
    try:
        ingestar(BaseVectorial())
    except (ValueError, ErrorDeBase) as error:
        raise SystemExit(f"Error: {error}")
    except ERRORES_LLM as error:
        raise SystemExit(f"Error: {describir_error(error)}")

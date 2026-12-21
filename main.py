"""Prueba el RAG con una pregunta que está en los documentos y una pregunta trampa.

También acepta una pregunta propia: python main.py "¿Cuándo se puede desplegar?"
"""

import asyncio
import logging
import sys

from errores import ERRORES_LLM, describir_error
from ingest import ingestar
from rag import crear_cadena_rag, get_rag_response
from vectorstore import BaseVectorial, ErrorDeBase

PREGUNTAS = {
    "Pregunta con respuesta": "¿Cada cuántos días vencen los secretos de una aplicación?",
    # El tema está en los documentos (los cobros), pero este dato no.
    "Pregunta trampa": "¿Qué comisión cobra Faro por cada pago con tarjeta?",
}


async def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    logging.getLogger("pipeline").setLevel(logging.INFO)

    preguntas = {"Tu pregunta": sys.argv[1]} if len(sys.argv) > 1 else PREGUNTAS
    try:
        base = BaseVectorial()
        ingestar(base)  # si la base ya está al día, no indexa de nuevo
        cadena = crear_cadena_rag(base)
    except (ValueError, ErrorDeBase) as error:
        print(f"Error de configuración: {error}")
        return
    except ERRORES_LLM as error:
        print(f"Falló el proveedor: {describir_error(error)}")
        return

    for titulo, pregunta in preguntas.items():
        print(f"\n--- {titulo} ---\n{pregunta}\n", flush=True)
        resultado = await get_rag_response(pregunta, cadena)
        if resultado is None:
            print("No se pudo responder.", flush=True)
            continue
        print(f"Respuesta: {resultado.respuesta}", flush=True)
        for r in resultado.referencias:
            print(f"  - {r.fuente}, fragmento {r.fragmento} (distancia {r.distancia})")


if __name__ == "__main__":
    asyncio.run(main())

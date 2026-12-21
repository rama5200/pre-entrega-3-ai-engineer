"""Prueba el pipeline con un texto claro y con uno ambiguo (prueba de estrés)."""

import asyncio
import logging

from chain import crear_cadena, process_text

TEXTOS = {
    "Texto claro": (
        "ERROR 503: la API en FastAPI no responde. Redis da timeouts y PostgreSQL "
        "llegó al máximo de conexiones."
    ),
    "Texto ambiguo": "Desde ayer la página anda medio lenta, pero a veces no.",
}


async def main() -> None:
    # Solo se muestran los logs del pipeline, no los de las librerías.
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    logging.getLogger("pipeline").setLevel(logging.INFO)

    try:
        cadena = crear_cadena()
    except ValueError as error:
        print(f"Error de configuración: {error}")
        return

    for titulo, texto in TEXTOS.items():
        print(f"\n--- {titulo} ---\n{texto}\n", flush=True)
        resultado = await process_text(texto, cadena)
        if resultado:
            print(resultado.model_dump_json(indent=2), flush=True)
        else:
            print("No se pudo analizar el texto.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

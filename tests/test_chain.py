"""Pruebas del pipeline con un modelo falso: no gastan ni necesitan API key."""

import asyncio
import logging

import httpx2
import openai
import pytest
from pydantic import ValidationError

from chain import MAX_INTENTOS, crear_cadena, process_text
from modelo_falso import ModeloFalso, respuesta_falsa
from schemas import AnalisisTecnico

VALIDO = {
    "tecnologias": ["Redis"],
    "nivel_de_criticidad": "alta",
    "resumen_tecnico": "Redis no responde.",
}
BUENA = respuesta_falsa(VALIDO)
SIN_TECNOLOGIAS = respuesta_falsa(VALIDO | {"tecnologias": []})


def analizar(*respuestas) -> AnalisisTecnico | None:
    cadena = crear_cadena(ModeloFalso(responses=list(respuestas)))
    return asyncio.run(process_text("Redis no responde", cadena))


@pytest.fixture(autouse=True)
def capturar_logs(caplog):
    caplog.set_level(logging.INFO, logger="pipeline")


def test_devuelve_un_objeto_validado(caplog):
    assert analizar(BUENA) == AnalisisTecnico(**VALIDO)
    assert "Validación OK" in caplog.text


@pytest.mark.parametrize(
    "mala",
    [
        SIN_TECNOLOGIAS,
        respuesta_falsa(VALIDO | {"nivel_de_criticidad": "urgente"}),
        respuesta_falsa({"tecnologias": ["Redis"]}),
        respuesta_falsa("esto no es JSON"),
    ],
    ids=["lista vacia", "criticidad invalida", "faltan campos", "no es JSON"],
)
def test_reintenta_si_la_respuesta_viene_mal(mala, caplog):
    assert analizar(mala, BUENA) == AnalisisTecnico(**VALIDO)
    assert "Respuesta rechazada" in caplog.text
    assert "Intento 2 de" in caplog.text


def test_detecta_una_respuesta_cortada_aunque_parezca_valida(caplog):
    # LangChain completa este JSON y obtiene un objeto "válido" con el resumen a medias.
    cortada = respuesta_falsa(
        '{"tecnologias": ["Redis"], "nivel_de_criticidad": "alta", '
        '"resumen_tecnico": "Redis no resp',
        finish_reason="length",
    )
    assert analizar(cortada, BUENA).resumen_tecnico == "Redis no responde."
    assert "finish_reason: length" in caplog.text


def test_si_siempre_falla_devuelve_none(caplog):
    # La última es buena, pero no se llega a pedir: ya se agotaron los intentos.
    assert analizar(*[SIN_TECNOLOGIAS] * MAX_INTENTOS, BUENA) is None
    assert caplog.text.count("Respuesta rechazada") == MAX_INTENTOS


def test_una_key_invalida_no_corta_el_programa(caplog):
    class ModeloSinPermiso(ModeloFalso):
        def _generate(self, *args, **kwargs):
            respuesta = httpx2.Response(401, request=httpx2.Request("POST", "http://x"))
            raise openai.AuthenticationError("401", response=respuesta, body=None)

    cadena = crear_cadena(ModeloSinPermiso(responses=[]))
    assert asyncio.run(process_text("Redis no responde", cadena)) is None
    assert "La API key es inválida" in caplog.text
    assert "Intento 2" not in caplog.text


@pytest.mark.parametrize(
    "cambio",
    [{"tecnologias": []}, {"tecnologias": [" "]}, {"resumen_tecnico": ""}],
)
def test_el_esquema_rechaza_campos_vacios(cambio):
    with pytest.raises(ValidationError):
        AnalisisTecnico(**(VALIDO | cambio))

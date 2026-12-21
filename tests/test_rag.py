"""Pruebas del RAG. No usan API key: el modelo es falso y los embeddings son locales."""

import asyncio
import logging

import pytest

import ingest
from chain import MAX_INTENTOS
from ingest import fragmentar, ingestar
from modelo_falso import ModeloFalso, ModeloFalsoRAG, respuesta_falsa
from rag import crear_cadena_rag, get_rag_response
from vectorstore import TOP_K, BaseVectorial

PREGUNTA = "¿Cada cuántos días vencen los secretos de una aplicación?"
TRAMPA = "¿Qué comisión cobra Faro por cada pago con tarjeta?"
BUENA = respuesta_falsa({"respuesta": "A los 90 días.", "fragmentos_usados": [1]})


@pytest.fixture(autouse=True)
def preparar(caplog, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setenv("EMBEDDINGS_PROVIDER", "local")
    caplog.set_level(logging.INFO, logger="pipeline")


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("EMBEDDINGS_PROVIDER", "local")
        base = BaseVectorial(carpeta=tmp_path_factory.mktemp("db"))
    ingestar(base)
    return base


def responder(base, pregunta, *respuestas):
    modelo = ModeloFalso(responses=list(respuestas)) if respuestas else ModeloFalsoRAG()
    return asyncio.run(get_rag_response(pregunta, crear_cadena_rag(base, modelo)))


# --- Ingesta ---


def test_los_fragmentos_tienen_500_tokens_y_overlap():
    tokens = ingest.divisor._length_function
    por_archivo = {}
    for f in fragmentar():
        por_archivo.setdefault(f.metadata["fuente"], []).append(f.page_content)
    assert len(por_archivo) == 4
    for textos in por_archivo.values():
        # El último fragmento de cada archivo es lo que sobra y puede ser más corto.
        assert all(500 <= tokens(t) <= 600 for t in textos[:-1])
        for anterior, siguiente in zip(textos, textos[1:]):
            comienzo = siguiente[:14]  # lo primero ya estaba en el anterior
            assert comienzo in anterior


def test_no_reindexa_si_nada_cambio_y_persiste(tmp_path, monkeypatch):
    datos, db = tmp_path / "data", tmp_path / "db"
    datos.mkdir()
    (datos / "a.md").write_text("Los pedidos se borran a los 7 días.", encoding="utf-8")
    (datos / "b.txt").write_text("La guardia rota los lunes.", encoding="utf-8")
    assert ingestar(BaseVectorial(carpeta=db), datos) == (2, 0)

    # Otra instancia sobre la misma carpeta encuentra lo guardado y no guarda de nuevo.
    base = BaseVectorial(carpeta=db)
    with monkeypatch.context() as mp:
        mp.setattr(base, "guardar", lambda _: pytest.fail("no debería indexar"))
        assert ingestar(base, datos) == (0, 0)

    # Si un archivo cambia, reemplaza su fragmento; si se elimina, lo borra.
    (datos / "a.md").write_text("Los pedidos se borran a los 9 días.", encoding="utf-8")
    (datos / "b.txt").unlink()
    assert ingestar(base, datos) == (1, 2)
    assert len(base.ids()) == 1


# --- Búsqueda ---


@pytest.mark.parametrize(
    ("pregunta", "fuente"),
    [
        (PREGUNTA, "autenticacion.md"),
        ("¿Cuántas llamadas por minuto puedo hacer en producción?", "limites.md"),
        ("¿Qué días se puede desplegar a producción?", "despliegues.md"),
        ("¿Quién atiende la alerta si la guardia no responde?", "incidentes.md"),
    ],
)
def test_encuentra_el_documento_correcto(base, pregunta, fuente):
    encontrados = asyncio.run(base.buscar(pregunta))
    assert len(encontrados) == TOP_K
    assert fuente in [doc.metadata["fuente"] for doc, _ in encontrados]


def test_filtra_por_metadatos(base):
    encontrados = asyncio.run(base.buscar(PREGUNTA, where={"fuente": "limites.md"}))
    assert {doc.metadata["fuente"] for doc, _ in encontrados} == {"limites.md"}


# --- Respuesta ---


def test_responde_con_referencias(base):
    r = responder(base, PREGUNTA)
    assert "90 días" in r.respuesta
    assert r.referencias[0].fuente == "autenticacion.md"
    assert "90 días" in r.referencias[0].texto


def test_no_lo_se_va_sin_referencias(base):
    r = responder(
        base, TRAMPA, respuesta_falsa({"respuesta": "No lo sé.", "fragmentos_usados": [1]})
    )
    assert r.respuesta == "No lo sé"
    assert r.referencias == []


@pytest.mark.parametrize(
    "mala",
    [
        respuesta_falsa({"respuesta": "Cobra el 3 %.", "fragmentos_usados": []}),
        respuesta_falsa({"respuesta": "Cobra el 3 %.", "fragmentos_usados": [9]}),
        respuesta_falsa("esto no es JSON"),
        respuesta_falsa('{"respuesta": "A los 9', finish_reason="length"),
    ],
    ids=["sin citas", "cita inexistente", "no es JSON", "cortada"],
)
def test_rechaza_respuestas_sin_respaldo_y_reintenta(base, mala, caplog):
    assert responder(base, PREGUNTA, mala, BUENA).respuesta == "A los 90 días."
    assert "Intento 2 de" in caplog.text
    assert responder(base, PREGUNTA, *[mala] * MAX_INTENTOS) is None


def test_base_vacia_avisa_que_falta_la_ingesta(tmp_path):
    with pytest.raises(ValueError, match="ingest.py"):
        crear_cadena_rag(BaseVectorial(carpeta=tmp_path))

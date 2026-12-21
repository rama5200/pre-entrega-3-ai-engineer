# Pre-entrega 3: sistema de recuperación semántica local (RAG)

Responde preguntas usando solo lo que dicen los documentos de la carpeta `data/` y cita de dónde sacó cada respuesta. Si el dato no está, contesta "No lo sé". Está hecho con ChromaDB, LangChain (LCEL) y Pydantic, sobre la base de la [pre-entrega 2](https://github.com/rama5200/pre-entrega-2-ai-engineer).

El dataset de ejemplo son cuatro manuales técnicos de Faro, una plataforma **inventada**. Como ningún modelo la conoce de antes, una respuesta correcta solo puede salir de los documentos.

## Cómo ejecutarlo

1. Creá y activá el entorno virtual.

   Windows (PowerShell):

   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   Linux o macOS:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Instalá las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Copiá `.env.example` como `.env` y completá los datos (en PowerShell también funciona `cp`):

   ```bash
   cp .env.example .env
   ```

4. Cargá los documentos en ChromaDB:

   ```bash
   python ingest.py
   ```

   La primera vez descarga el modelo de embeddings (unos 80 MB) y la tabla de tokens.

5. Ejecutá las dos pruebas, o hacé tu propia pregunta:

   ```bash
   python main.py
   python main.py "¿Se puede desplegar un viernes?"
   ```

Las preguntas propias necesitan un modelo real: en modo `mock`, la respuesta es siempre "No lo sé".

Para usar tus propios documentos, poné archivos `.txt` o `.md` en `data/` y volvé a correr `python ingest.py`.

## Las dos pruebas

Salida con `LLM_PROVIDER=mock` (sin las líneas de log):

```text
--- Pregunta con respuesta ---
¿Cada cuántos días vencen los secretos de una aplicación?

Respuesta: Los secretos vencen a los 90 días.
  - autenticacion.md, fragmento 1 (distancia 0.32)

--- Pregunta trampa ---
¿Qué comisión cobra Faro por cada pago con tarjeta?

Respuesta: No lo sé
```

La trampa es a propósito cercana: los manuales hablan de cobros con tarjeta, pero nunca de una comisión.

En modo `mock` la búsqueda en ChromaDB es real, pero la respuesta la escribe un modelo falso que solo conoce la primera pregunta. Sirve para ver el recorrido gratis. Para comprobar que un modelo real no inventa, usá `LLM_PROVIDER=openai` o `anthropic`.

## Variables de entorno

| Variable | Valor | Cuándo hace falta |
|---|---|---|
| `LLM_PROVIDER` | `openai`, `anthropic` o `mock` | Siempre (si falta, usa `mock`) |
| `EMBEDDINGS_PROVIDER` | `local` u `openai` | Opcional (si falta, usa `local`) |
| `OPENAI_API_KEY` | Tu key de OpenAI | Si alguna de las dos anteriores es `openai` |
| `OPENAI_MODEL` | Por defecto, `gpt-6-luna` | Opcional |
| `ANTHROPIC_API_KEY` | Tu key de Anthropic | Con `LLM_PROVIDER=anthropic` |
| `ANTHROPIC_MODEL` | Por defecto, `claude-haiku-5-5` | Opcional |

El `.env` y la carpeta `vectorstore/` están en `.gitignore`: ni las keys ni la base se suben al repositorio.

## Cómo funciona

```text
Ingesta:   data/*.md -> fragmentos -> embeddings -> ChromaDB (./vectorstore)
Consulta:  pregunta -> embedding -> 4 fragmentos -> prompt -> modelo -> RespuestaRAG
```

### Ingesta (`ingest.py`)

- **Chunking:** `RecursiveCharacterTextSplitter` con un máximo de 600 tokens y 50 de overlap. Los fragmentos quedan de 500 tokens o más, salvo el último de cada archivo, que se lleva lo que sobra. Corta al final de una oración, nunca en el medio.
- **No indexa dos veces:** el ID de cada fragmento es un hash de su contenido. Antes de guardar, compara con los IDs que ya están en la base y solo calcula embeddings de lo nuevo. También borra los fragmentos de archivos que cambiaron o ya no existen.

### Búsqueda (`vectorstore.py` y `embeddings.py`)

- **Mismo modelo para indexar y consultar:** las dos partes usan `crear_embeddings()`. Además, cada modelo tiene su propia colección. Si cambiás `EMBEDDINGS_PROVIDER`, `ingest.py` arma una colección nueva en lugar de mezclar vectores.
- **Modelo local:** `all-MiniLM-L6-v2` lee hasta 256 tokens e ignora el resto, así que un fragmento de 600 quedaría a medias. Para evitarlo, cada fragmento se parte en ventanas y se promedian sus vectores. Está entrenado sobre todo en inglés; `text-embedding-3-small` (`openai`) es multilingüe.
- **`TOP_K = 4`:** en una prueba con 18 preguntas sobre estos manuales, el modelo local trajo el fragmento correcto en 17 con 4 resultados y en 16 con 3.
- **Filtro opcional:** `buscar(pregunta, where={"fuente": "limites.md"})` busca en un solo archivo.

### Respuesta (`rag.py`)

`get_rag_response(query)` ejecuta la cadena LCEL con `ainvoke`:

```python
recuperar = RunnablePassthrough.assign(encontrados=itemgetter("pregunta") | RunnableLambda(base.buscar))
generar = RunnablePassthrough.assign(contexto=...) | prompt | model | verificar_final | parser
```

El modelo devuelve un JSON con la respuesta y los números de los fragmentos que usó. Un `PydanticOutputParser` lo valida, y el código cambia esos números por las referencias reales: archivo, fragmento, distancia y texto.

Contra las respuestas inventadas hay dos barreras:

1. **El prompt** ordena responder solo con el contexto y decir "No lo sé" si el dato no está.
2. **El código** rechaza una respuesta que no cita fragmentos, o que cita uno que no existe, y vuelve a preguntar hasta 3 veces en total. Esto no comprueba que el texto citado diga lo mismo que la respuesta: por eso las referencias incluyen el texto, para poder revisarlo.

Si algo falla (key inválida, límite de uso, base vacía), el motivo queda en el log y la función devuelve `None`.

## Tests

```bash
python -m pytest -v
```

No usan API key. Prueban la ingesta, la persistencia, la búsqueda y los controles de la respuesta, además del pipeline de la entrega 2.

## Archivos

Nuevos en esta entrega:

| Archivo | Qué hace |
|---|---|
| `data/` | Dataset de ejemplo: cuatro manuales en Markdown |
| `ingest.py` | Fragmenta los documentos y los guarda en ChromaDB |
| `embeddings.py` | Elige el modelo de embeddings |
| `vectorstore.py` | Guarda, busca y borra en ChromaDB |
| `rag.py` | El prompt, la cadena RAG y `get_rag_response()` |
| `main.py` | Las dos pruebas |
| `tests/test_rag.py` | Tests del RAG |

`schemas.py` suma `RespuestaRAG` y `Referencia`, y `modelo_falso.py` suma el modelo falso del RAG.

De las entregas anteriores se reutilizan `config.py`, `errores.py` y, de `chain.py`, la creación del modelo y los reintentos. El pipeline de la entrega 2 se prueba con `python demo_extraccion.py` y los clientes de la entrega 1, con `python demo_clientes.py`.

# Pre-entrega 2: pipeline de extracción validado

Recibe un texto técnico suelto (un log de error, una descripción de arquitectura) y devuelve un objeto validado con las tecnologías, la criticidad y un resumen. Está hecho con LangChain (LCEL) y Pydantic, sobre la base de la [pre-entrega 1](https://github.com/rama5200/pre-entrega-1-ai-engineer).

## Ejemplo

Entrada:

```text
ERROR 503: la API en FastAPI no responde. Redis da timeouts y PostgreSQL llegó al máximo de conexiones.
```

Salida (con `LLM_PROVIDER=mock`; con un modelo real, el resumen cambia):

```json
{
  "tecnologias": ["FastAPI", "Redis", "PostgreSQL"],
  "nivel_de_criticidad": "alta",
  "resumen_tecnico": "API con caché en Redis y persistencia en PostgreSQL; cuello de botella en conexiones concurrentes."
}
```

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

4. Ejecutá el programa:

   ```bash
   python main.py
   ```

`main.py` analiza un texto claro y uno ambiguo (la prueba de estrés). Con `LLM_PROVIDER=mock` funciona gratis y sin API key: las respuestas son fijas, y la primera del texto ambiguo viene mal a propósito para que se vea un reintento:

```text
INFO: Intento 1 de 3: consultando al modelo
WARNING: Respuesta rechazada: tecnologias: List should have at least 1 item after validation, not 0
INFO: Intento 2 de 3: consultando al modelo
INFO: Validación OK: 1 tecnologías, criticidad media
```

Para correr los tests, que tampoco usan API key:

```bash
python -m pytest -v
```

## Variables de entorno

| Variable | Valor | Cuándo hace falta |
|---|---|---|
| `LLM_PROVIDER` | `openai`, `anthropic` o `mock` | Siempre (si falta, usa `mock`) |
| `OPENAI_API_KEY` | Tu key de OpenAI | Con `openai` |
| `OPENAI_MODEL` | Por defecto, `gpt-6-luna` | Opcional |
| `ANTHROPIC_API_KEY` | Tu key de Anthropic | Con `anthropic` |
| `ANTHROPIC_MODEL` | Por defecto, `claude-haiku-5-5` | Opcional |

El `.env` está en `.gitignore`: las keys no se suben al repositorio.

## Cómo funciona

```python
cadena = prompt | model.with_structured_output(AnalisisTecnico, ...) | RunnableLambda(verificar)
cadena.with_retry(...)
```

1. **`prompt`**: un `ChatPromptTemplate` con dos variables, `{texto}` y `{instrucciones_formato}`.
2. **`model.with_structured_output(AnalisisTecnico)`**: el modelo responde un JSON con la forma del esquema, y LangChain lo convierte en un objeto de Pydantic.
3. **`verificar`**: revisa el `finish_reason` antes de aceptar el objeto. Hace falta porque LangChain completa los JSON cortados: un resumen por la mitad podría pasar como válido. Para tener ese dato se usa `include_raw=True`.
4. **`.with_retry()`**: si la respuesta vino cortada, mal formada o no cumple el esquema, vuelve a preguntar, hasta 3 intentos en total.

`process_text(text)` ejecuta la cadena con `await cadena.ainvoke(...)` y registra cada intento en el log. Nunca corta el programa por un error del modelo o del proveedor:

| Qué pasa | Qué hace |
|---|---|
| Respuesta cortada, mal formada o inválida | Reintenta. Después de 3 intentos, devuelve `None` |
| Límite de uso, red o error 5xx | Lo reintenta el SDK (`max_retries`). Si sigue, devuelve `None` |
| API key inválida o el modelo se niega a responder | No reintenta, porque no serviría. Devuelve `None` |

En todos los casos el motivo queda en el log. Si falta la API key en el `.env`, `main.py` muestra un error de configuración.

## Archivos

Nuevos en esta entrega:

| Archivo | Qué hace |
|---|---|
| `schemas.py` | Suma `AnalisisTecnico`, el modelo de Pydantic de la salida |
| `chain.py` | El prompt, el modelo, la cadena con reintentos y `process_text()` |
| `modelo_falso.py` | Modelo falso de LangChain, para el modo `mock` y los tests |
| `main.py` | Script de prueba asíncrono |
| `tests/test_chain.py` | Tests del pipeline |

De la entrega 1 se reutilizan `config.py` (lee el `.env`), `errores.py` (mensajes de error, timeout y reintentos de red) y `ModelConfig`. También siguen los clientes propios (`base.py`, `cliente_*.py` y `manager.py`), que ahora se prueban con `python demo_clientes.py`. El pipeline no los usa: su lugar lo ocupan `ChatOpenAI` y `ChatAnthropic`.

# Pre-entrega 1: cliente de LLM asíncrono

Un cliente en Python 3.12 que habla con OpenAI o Anthropic usando el mismo código. El proveedor se elige en el archivo `.env`. Incluye respuesta completa, streaming, validación con Pydantic y manejo de errores.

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

`main.py` pregunta "¿Qué es la entropía?" dos veces: primero en modo normal y después en streaming. Con `LLM_PROVIDER=mock` funciona gratis y sin API key.

## Variables de entorno

| Variable | Valor | Cuándo hace falta |
|---|---|---|
| `LLM_PROVIDER` | `openai`, `anthropic` o `mock` | Siempre (si falta, usa `mock`) |
| `OPENAI_API_KEY` | Tu key de OpenAI | Con `openai` |
| `OPENAI_MODEL` | Por defecto, `gpt-6-luna` | Opcional |
| `ANTHROPIC_API_KEY` | Tu key de Anthropic | Con `anthropic` |
| `ANTHROPIC_MODEL` | Por defecto, `claude-haiku-5-5` | Opcional |

El `.env` está en `.gitignore`: las keys no se suben al repositorio.

## Archivos

| Archivo | Qué hace |
|---|---|
| `schemas.py` | Modelos de Pydantic: `ChatMessage`, `ModelConfig` y `ModelResponse` |
| `config.py` | Lee el `.env` |
| `base.py` | `BaseLLMClient`, la clase abstracta con `generate()` y `stream()` |
| `cliente_openai.py` | `OpenAIClient`, con `AsyncOpenAI` |
| `cliente_anthropic.py` | `AnthropicClient`, con `AsyncAnthropic` |
| `cliente_mock.py` | `MockClient`, un cliente falso para probar sin gastar |
| `errores.py` | Convierte las excepciones de los SDK en mensajes claros |
| `manager.py` | `AsyncLLMManager`, que elige el cliente según `LLM_PROVIDER` |
| `main.py` | Prueba el modo normal y el streaming |

## Manejo de errores

- Los errores temporales (límite de uso, red, timeout y errores 5xx) se reintentan hasta 3 veces, con una espera que crece en cada intento. Lo hacen los SDK oficiales con `max_retries`.
- Si el error continúa, o si la API key es inválida, el programa no se corta: `generate()` devuelve un `ModelResponse` con el campo `error`, y `stream()` termina con un fragmento que empieza con `[Error]`.

## Diferencias entre proveedores

- **Temperatura:** `ModelConfig` la valida entre 0 y 2. OpenAI la usa. Los modelos actuales de Claude no la aceptan, así que `AnthropicClient` no la envía.
- **Modelos de OpenAI:** el cliente apaga el razonamiento (`reasoning_effort="none"`) para poder usar la temperatura. Si cambiás `OPENAI_MODEL`, elegí uno que acepte ese valor, como `gpt-6-luna` o `gpt-6-sol`.
- **`max_tokens` en Claude:** incluye los tokens de razonamiento. Con un valor muy bajo, el modelo puede quedarse sin lugar para el texto.

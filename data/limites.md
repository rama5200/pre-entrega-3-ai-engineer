# Límites de uso y errores de la API de Faro

Este manual describe cuántas llamadas acepta la API de Faro, qué pasa cuando una aplicación se excede y cómo hay que tratar cada error.

## Límites por aplicación

Cada aplicación puede hacer hasta 600 llamadas por minuto en el ambiente de producción y hasta 60 llamadas por minuto en el ambiente de pruebas. La ruta `/v2/token` se cuenta aparte y acepta 10 llamadas por minuto en los dos ambientes.

El límite se calcula con una ventana deslizante de 60 segundos, no con minutos de reloj. Esto quiere decir que esperar al minuto siguiente no reinicia el contador: el cupo se libera de a poco, a medida que las llamadas viejas salen de la ventana.

Todas las respuestas traen dos encabezados. `X-Faro-Restantes` indica cuántas llamadas quedan en la ventana actual. `X-Faro-Reinicio` indica en cuántos segundos se libera el próximo cupo. Una aplicación bien hecha lee estos valores y baja el ritmo antes de llegar al límite.

Para pedir un aumento hay que completar el formulario Ampliación de cupo del panel, con el volumen esperado y el motivo. El equipo de Plataforma responde en un máximo de 5 días hábiles. El cupo ampliado no puede superar las 3000 llamadas por minuto.

## Tamaño de los pedidos

El cuerpo de una llamada no puede superar los 2 MB. Un pedido admite hasta 200 líneas de productos. Para cargar muchos pedidos juntos existe la ruta `/v2/pedidos/lote`, que acepta hasta 500 pedidos por llamada y los procesa en segundo plano.

La carga por lote devuelve un identificador de trabajo. El avance se consulta en `/v2/trabajos` con ese identificador. Los resultados de un trabajo se pueden descargar durante 7 días y después se eliminan.

## Códigos de error

El código 400 indica que los datos están mal formados. La respuesta trae una lista con cada campo que falló. Repetir la llamada sin corregir los datos da siempre el mismo resultado, así que no hay que reintentar.

El código 409 indica un conflicto: otra aplicación modificó el pedido antes. Hay que volver a leer el pedido, aplicar el cambio sobre la versión nueva y enviarlo otra vez.

El código 429 indica que se superó el límite de uso. La respuesta trae el encabezado `Retry-After`, con los segundos que hay que esperar. Si una aplicación sigue llamando sin respetar esa espera y acumula 100 respuestas 429 en 10 minutos, Faro la bloquea durante 1 hora.

Los códigos 500, 502 y 503 indican una falla del lado de Faro. En estos casos sí conviene reintentar, con una espera que crezca en cada intento: 1 segundo, después 2, después 4. Se recomienda un máximo de 5 intentos y sumar una variación al azar, para que todas las aplicaciones no reintenten al mismo tiempo.

## Idempotencia

Crear un pedido dos veces por un reintento es un problema grave. Para evitarlo, toda llamada que crea un pedido debe llevar el encabezado `Idempotency-Key` con un valor único, por ejemplo un UUID. Si Faro recibe dos llamadas con la misma clave, crea el pedido una sola vez y devuelve la misma respuesta en las dos.

Las claves se recuerdan durante 24 horas. Si se reutiliza una clave con datos distintos, la API responde con el código 422 y no crea nada.

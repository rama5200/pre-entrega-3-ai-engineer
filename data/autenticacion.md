# Autenticación y permisos de Faro

Faro es la plataforma interna que recibe y distribuye los pedidos de la empresa. Este manual explica cómo se identifica una aplicación ante su API y qué puede hacer cada una.

## Credenciales

Cada aplicación tiene un par de credenciales: un identificador público, que empieza con `faro_id_`, y un secreto, que empieza con `faro_sk_`. El secreto se muestra una sola vez, en el momento de crearlo. Si se pierde, no se puede recuperar: hay que generar uno nuevo desde el panel, en la sección Aplicaciones.

Los secretos vencen a los 90 días. El panel avisa por correo a los responsables de la aplicación 15 días antes y vuelve a avisar 3 días antes. Durante la rotación conviven dos secretos válidos por un máximo de 48 horas, para que el cambio se pueda hacer sin cortar el servicio. Pasado ese plazo, el secreto viejo deja de funcionar aunque la aplicación todavía lo esté usando.

Los secretos se guardan en el gestor de secretos de la empresa. Está prohibido escribirlos en el código, en archivos de configuración versionados o en mensajes de chat. Si un secreto queda expuesto, hay que revocarlo de inmediato desde el panel y avisar al equipo de Seguridad en el canal `#seguridad-urgente`. No hace falta esperar una autorización para revocarlo.

## Tokens de acceso

Para llamar a la API, la aplicación cambia sus credenciales por un token de acceso. El pedido se hace con el método POST a la ruta `/v2/token`. La respuesta trae el token y la cantidad de segundos que le quedan de vida.

Un token de acceso dura 30 minutos. No existe un token de renovación: cuando vence, se pide otro con las mismas credenciales. Se recomienda guardar el token en memoria y pedir uno nuevo cuando le queden menos de 2 minutos. Pedir un token por cada llamada es un error frecuente, porque la ruta `/v2/token` tiene su propio límite de uso y la aplicación puede quedar bloqueada.

El token viaja en el encabezado `Authorization`, con el prefijo `Bearer`. Si falta o venció, la API responde con el código 401. Si el token es válido pero la aplicación no tiene permiso para esa operación, responde con el código 403. En el primer caso sirve pedir un token nuevo. En el segundo no: hay que pedir el permiso que falta.

## Roles

Faro tiene tres roles. El rol `lector` permite consultar pedidos y estados. El rol `operador` suma la creación y la modificación de pedidos. El rol `administrador` suma la cancelación masiva, la gestión de aplicaciones y el acceso al registro de auditoría.

Toda aplicación nueva empieza con el rol `lector`. Para subir a `operador` alcanza con la aprobación del líder del equipo dueño de la aplicación. Para subir a `administrador` hacen falta dos aprobaciones: la del líder del equipo y la de Seguridad. El rol `administrador` se otorga por un máximo de 30 días y después vuelve solo a `operador`.

## Registro de auditoría

Cada operación que modifica datos queda en el registro de auditoría, con la aplicación, el usuario, la hora y los valores anteriores. Los registros se conservan durante 13 meses. No se pueden editar ni borrar, ni siquiera con el rol `administrador`.

Las consultas de solo lectura no se registran, salvo las que devuelven datos personales de clientes. Para revisar el registro se usa la sección Auditoría del panel, que permite filtrar por aplicación, por fecha y por tipo de operación.

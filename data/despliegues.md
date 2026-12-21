# Despliegues de Faro

Este manual explica cómo llega un cambio de código a producción, quién lo aprueba y cómo se vuelve atrás si algo sale mal.

## Ambientes

Faro tiene tres ambientes. En desarrollo cada equipo prueba lo que quiere y los datos se borran todos los domingos a la noche. En pruebas se valida cada versión con datos anonimizados. En producción están los pedidos reales.

Ningún dato de producción se puede copiar a los otros ambientes sin pasar antes por el proceso de anonimización, que corre todas las madrugadas y reemplaza nombres, direcciones, teléfonos y correos.

## Camino de un cambio

Todo cambio empieza con un pull request. Para integrarlo hacen falta dos cosas: que pasen todas las pruebas automáticas y que lo apruebe al menos una persona que no haya escrito el código. Si el cambio toca el módulo de cobros, hacen falta dos aprobaciones y una tiene que ser del equipo de Pagos.

Cuando el cambio se integra, se despliega solo en el ambiente de pruebas. Tiene que pasar ahí al menos 4 horas sin errores nuevos antes de avanzar a producción.

## Ventana de despliegue

Los despliegues a producción se hacen de lunes a jueves, entre las 10 y las 16 horas. Los viernes, los feriados y las vísperas de feriado no se despliega. La idea es que siempre haya gente disponible por si aparece un problema.

En noviembre hay un congelamiento de dos semanas por la temporada alta de ventas. Durante ese período solo se aceptan arreglos urgentes, con la aprobación de la gerencia de Tecnología.

Un arreglo urgente puede salir fuera de la ventana si hay un incidente abierto de severidad 1 o 2. En ese caso alcanza con la aprobación de la persona que coordina el incidente, y la revisión del código se completa al día siguiente.

## Despliegue gradual

La versión nueva no reemplaza a la anterior de golpe. Primero recibe el 5 % del tráfico durante 15 minutos. Si los indicadores están bien, pasa al 25 % durante 30 minutos y después al 100 %.

El sistema mira dos indicadores en cada etapa: el porcentaje de respuestas con error y el tiempo de respuesta. Si los errores superan el 1 % o el tiempo de respuesta sube más de un 20 % respecto de la versión anterior, el despliegue se detiene solo y el tráfico vuelve a la versión anterior.

## Vuelta atrás

Para volver atrás a mano se usa el comando `faro rollback`, que restaura la versión anterior en menos de 3 minutos. Cualquier integrante de la guardia puede ejecutarlo sin pedir permiso. Es preferible volver atrás y analizar después que buscar la causa con el problema activo.

Se conservan las últimas 10 versiones. Para restaurar una más vieja hay que reconstruirla desde el repositorio, lo que lleva unos 25 minutos.

Los cambios en la base de datos necesitan un cuidado especial, porque `faro rollback` no los deshace. Por eso toda migración tiene que ser compatible con la versión anterior del código. Borrar una columna, por ejemplo, se hace en dos despliegues: en el primero el código deja de usarla y en el segundo, al menos una semana después, se elimina.

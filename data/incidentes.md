# Gestión de incidentes de Faro

Este manual describe qué hacer cuando Faro falla: cómo se clasifica el problema, quién responde, cómo se comunica y qué se hace después.

## Severidades

La severidad 1 es una caída total o una pérdida de datos: nadie puede crear pedidos o hay información dañada. La severidad 2 es una falla parcial que afecta a muchos clientes, por ejemplo cuando no funcionan los cobros con tarjeta. La severidad 3 es un problema menor que tiene una alternativa. La severidad 4 es un defecto visual o una molestia sin impacto en la operación.

Ante la duda entre dos niveles, se elige el más grave. Bajar la severidad más adelante es fácil y no tiene costo. Empezar con una severidad demasiado baja demora la respuesta.

## Guardia

La guardia es semanal y rota los lunes a las 9 de la mañana. Siempre hay una persona titular y una suplente. La alerta le llega primero a la titular. Si no la confirma en 10 minutos, le llega a la suplente. Si tampoco responde, a los 20 minutos se avisa a la gerencia de Tecnología.

El tiempo máximo para empezar a trabajar depende de la severidad. En severidad 1 son 15 minutos, a cualquier hora. En severidad 2 son 30 minutos, a cualquier hora. En severidad 3 es el siguiente día hábil. En severidad 4 se carga una tarea y se ordena con el resto del trabajo.

Quien hace la guardia recibe un día libre compensatorio por cada semana completa. Si además tuvo que atender un incidente entre las 0 y las 6 de la mañana, puede empezar la jornada siguiente al mediodía.

## Roles durante un incidente

En severidad 1 y 2 se nombra a una persona que coordina. Esa persona no toca el sistema: reparte tareas, toma decisiones y lleva el registro de lo que se va haciendo. Otra persona se ocupa de la comunicación. El resto investiga y aplica los arreglos.

Todo se conversa en un canal nuevo, con el nombre `#inc-` seguido de la fecha y una palabra que describa el problema. No se usan mensajes privados, porque lo que se habla ahí no queda disponible para el análisis posterior.

## Comunicación

En severidad 1 se publica un aviso en la página de estado dentro de los primeros 20 minutos y se actualiza cada 30 minutos, aunque no haya novedades. En severidad 2 el primer aviso sale dentro de la hora y se actualiza cada 2 horas. En severidad 3 y 4 no se publica nada.

Los avisos dicen qué funciona mal, a quién afecta y cuándo será la próxima actualización. No mencionan causas sin confirmar, ni nombran a personas o proveedores.

## Análisis posterior

Todo incidente de severidad 1 o 2 lleva un análisis escrito. Se publica dentro de los 5 días hábiles posteriores al cierre. Incluye la línea de tiempo, el impacto, las causas y una lista de acciones con responsable y fecha.

El análisis no busca culpables. Se describe qué permitió que el error llegara a producción, no quién lo cometió. Las acciones se revisan en la reunión mensual de Confiabilidad, y las que llevan más de 60 días abiertas se elevan a la gerencia.

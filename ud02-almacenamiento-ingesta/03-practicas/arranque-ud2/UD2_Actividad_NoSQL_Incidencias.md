# Tarea de clase · ¿Cómo guardarías las incidencias del centro?

**25 minutos · Por parejas · En un documento · Sin instalación ni programación · Entrega evaluable en Moodle.**

## El problema

El equipo de informática quiere dejar de buscar las averías en correos sueltos. Cada registro representa **una incidencia**. Estos datos son ficticios y los identificadores de técnicos no corresponden a personas reales.

| ID    | Aula | Fecha y hora     | Estado  | Técnico | Tipo      | Detalles                                        |
| ----- | ---- | ---------------- | ------- | ------- | --------- | ----------------------------------------------- |
| I-101 | A12  | 09/12/2026 09:10 | Abierta | T02     | Wi-Fi     | Punto de acceso AP-12; 8 dispositivos afectados |
| I-102 | A12  | 09/12/2026 09:40 | Cerrada | T01     | Proyector | Modelo PX-200; imagen intermitente              |
| I-103 | B04  | 09/12/2026 10:05 | Abierta | T02     | Proyector | Modelo PX-100; sin imagen                       |

El centro quiere poder:

1. Ver qué incidencias **abiertas** tiene cada técnico y en qué aula debe intervenir.
2. Abrir la ficha completa de una incidencia por su ID y ver los detalles propios de su tipo.
3. Mostrar las diez últimas incidencias de un aula, de la más reciente a la más antigua. Con esta muestra, para A12 deben aparecer **I-102 e I-101**, en ese orden.

## Qué tenéis que hacer

> **Recordatorio de PIA: CRISP-DM.** Es una forma de ordenar el trabajo con datos: primero entendemos qué se necesita y qué datos tenemos; después los preparamos, construimos una solución, la evaluamos y, si procede, la ponemos en uso. Aquí empezamos igual que en PIA, aunque no vamos a entrenar un modelo predictivo: **entender el problema** es identificar qué necesita consultar el equipo de informática; **entender los datos** es mirar qué representa cada fila, qué campos comparten las incidencias y cuáles cambian según el tipo. A partir de ahí, solo bocetamos cómo guardarlos. Por eso el primer paso es responder con la tabla, no elegir una base de datos.

1. **Comprended el caso (4 min).** Responded a las consultas 1 y 3 usando la tabla: ¿qué vería T02 y qué vería quien consultase A12? ¿Qué campos comparten todas las incidencias?
2. **Dibujad tres modelos (12 min).** En **SQL**, proponed tablas relacionadas e indicad sus claves y cómo localizaríais las abiertas de T02. En **MongoDB**, bosquejad dos documentos (I-101 e I-102) que muestren los campos comunes y los detalles distintos. En **Cassandra**, diseñad una tabla para la consulta 3: decidid por qué campo agrupar, cómo ordenar por fecha y cómo distinguir incidencias que coincidan en la misma hora registrada. No hace falta escribir consultas ni código.
3. **Tomad una decisión (5 min).** Elegid un modelo para el centro y justificadlo con una consulta concreta. Si mañana se piden las diez últimas incidencias de *un tipo* en todo el centro, ¿qué tendríais que cambiar o añadir?
4. **Puesta en común (4 min).** Dos parejas explican su elección y la contrapartida. No hay una única respuesta válida, pero la justificación debe apoyarse en una consulta concreta.

## Qué se entrega

Un documento por pareja, subido a la tarea de Moodle, con:

- las respuestas a las consultas 1 y 3 y la lista de campos comunes;
- el modelo SQL con tablas y claves, los dos documentos MongoDB y la tabla Cassandra;
- la decisión final justificada y qué cambiaríais para las últimas diez de un tipo en todo el centro.

No hace falta código ejecutable ni capturas: se evalúa el diseño y su justificación.

A continuación se hace el [cuestionario de NoSQL](UD2_Cuestionario_NoSQL.md) (10 preguntas, 10 puntos en total, 1 por pregunta).

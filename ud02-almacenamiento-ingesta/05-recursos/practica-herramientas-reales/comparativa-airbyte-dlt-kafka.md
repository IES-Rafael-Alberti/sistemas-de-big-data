# Comparativa · dlt, Airbyte y Kafka

> **Lectura de apoyo para UD2.** El objetivo es elegir una pieza según el
> problema, no instalar las tres herramientas. La ruta práctica de ingesta de
> esta unidad empieza con scripts y dlt; el material anterior de Airbyte se
> conserva como histórico.

## 1. Una situación de partida

Una tienda necesita reunir tres clases de información:

1. Cada noche recibe el **catálogo de productos** en un CSV.
2. Varias veces al día debe incorporar **cambios de pedidos** desde una base de
   datos.
3. Cuando una aplicación confirma un pedido, varios servicios necesitan conocer
   ese **evento** sin esperar al cierre del día.

Las tres necesidades implican movimiento de datos, pero no necesariamente se
resuelven con la misma herramienta. Antes de elegir, preguntamos: ¿cuál es la
fuente?, ¿dónde deben acabar los datos?, ¿cada cuánto los necesitamos?, ¿quién
mantendrá el proceso?

## 2. Qué problema aborda cada herramienta

| Herramienta | Qué es | Uso habitual | Pregunta principal |
|---|---|---|---|
| **dlt** | Librería Python para construir cargas y pipelines de datos | Describir fuentes y cargar datos en destinos compatibles, mediante código. | ¿Cómo implemento y mantengo esta carga desde Python? |
| **Airbyte** | Plataforma de integración de datos con conectores | Configurar y operar sincronizaciones entre fuentes y destinos. | ¿Cómo organizo y ejecuto integraciones con conectores? |
| **Apache Kafka** | Plataforma distribuida de eventos | Publicar, conservar y consumir flujos de mensajes mediante productores y consumidores. | ¿Cómo transporto eventos para que distintos consumidores los procesen? |

**dlt y Airbyte** cubren necesidades que pueden solaparse: la elección depende
del proyecto. **Kafka no sustituye directamente a ninguno de los dos**: opera en
otro nivel y puede convivir con un pipeline de integración.

En el caso anterior, una carga programada con dlt o un conector de una plataforma
ELT podría servir para el catálogo. Los cambios de pedidos requieren examinar
qué permite la fuente: consultas incrementales, CDC u otro mecanismo. Para los
eventos de confirmación podría intervenir Kafka; después hará falta un consumidor
que los procese o los cargue en un destino analítico.

## 3. dlt y Airbyte: criterios de elección

| Criterio | dlt | Airbyte |
|---|---|---|
| Forma habitual de trabajo | Código Python versionado con el proyecto. | Configuración de conectores y sincronizaciones mediante plataforma y, según el caso, código. |
| Fuentes y destinos | Fuentes y destinos disponibles para dlt o recursos implementados en Python. | Conectores disponibles para la versión y despliegue elegidos. |
| Ejecución y mantenimiento | Hay que preparar el entorno Python y decidir cómo ejecutar y supervisar el pipeline. | Hay que disponer de una instancia o servicio y mantener o contratar su operación. |
| Estado y repetición | Dependen del recurso, cursor, clave, destino y modo de escritura configurados. | Dependen del conector, del modo de sincronización y de la configuración. |
| Equipo | Puede encajar bien cuando se desea controlar la lógica desde Python. | Puede resultar útil cuando se gestionan varias integraciones desde una plataforma compartida. |

No es una competición entre «código» y «sin código»: ambas opciones requieren
entender datos, credenciales, cambios de esquema, fallos y costes. Tampoco
supondremos que un conector concreto existe o soporta una función sin
comprobarlo en la versión utilizada.

En la ruta de UD2 utilizaremos **dlt**. La práctica anterior de Airbyte se
conserva en `ud02-almacenamiento-ingesta/90-archivo/airbyte-antiguo/` como
histórico, sin descartar que más adelante pueda usarse como comparación si se
dispone de infraestructura.

## 4. Kafka y el flujo de eventos

En Kafka, de forma simplificada:

1. Un **productor** publica un evento en un *topic*.
2. El sistema conserva los eventos según su configuración de retención.
3. Uno o varios **consumidores** leen y procesan esos eventos; mantienen su
   posición de lectura o *offset*.

Un ejemplo de evento sería «pedido `p123` confirmado». Un consumidor podría
actualizar una vista analítica y otro enviar una notificación. Para construir
una solución completa todavía hay que decidir claves, orden, reintentos,
duplicados, seguridad y destino; **instalar un broker no resuelve por sí solo la
calidad ni la integración de los datos**.

**Redpanda** es una alternativa compatible con la API de Kafka que se utiliza
en un laboratorio existente de UD3. Antes de impartirlo habrá que revisar sus
versiones, recursos y funcionamiento en el equipo de aula; una medición aislada
en otro equipo no garantiza el mismo resultado.

## 5. Elegir y justificar

Para cada caso, indica una opción razonable, qué información adicional
necesitarías y una limitación:

1. Se recibe un CSV diario y el equipo ya mantiene scripts Python.
2. Una organización necesita operar muchas sincronizaciones con varias fuentes
   y equipos.
3. Tres aplicaciones deben reaccionar a un evento de pedido confirmado.
4. Se necesita conocer los cambios de una tabla y trasladarlos a un destino:
   ¿qué condiciones tendría que cumplir el origen para hacerlo de forma fiable?

Puede haber más de una solución válida. La comparación es una actividad de
razonamiento; **no añade por sí sola una entrega ni modifica ninguna rúbrica**.

## Para continuar

- Guía de la unidad:
  `ud02-almacenamiento-ingesta/01-teoria/UD2_02_Ingesta_con_scripts_y_dlt.md`.
- Práctica introductoria:
  `ud02-almacenamiento-ingesta/03-practicas/ingesta-dlt/README.md`.
- Referencia oficial: [dlt](https://dlthub.com/docs/),
  [Airbyte](https://docs.airbyte.com/) y
  [Apache Kafka](https://kafka.apache.org/documentation/).

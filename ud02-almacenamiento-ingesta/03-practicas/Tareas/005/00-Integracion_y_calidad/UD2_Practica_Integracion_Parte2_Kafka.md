# UD2 — Integración y calidad: Parte 2, cambios y Kafka

**Continuación de la misma tarea.** Parte del paquete `relevo/` de la [Parte 1](UD2_Practica_Integracion_Parte1_dlt.md): no regeneres datos ni cambies la ventana, el grano o las reglas. Esta segunda comprobación vale hasta 6 puntos; la tabla completa y la nota conjunta sobre 10 están en la Parte 1.

## Ruta de trabajo

1. Verifica los hashes del relevo y reconstruye el agregado batch inicial. Si no coincide, detente y explica la incidencia antes de seguir.
2. Sigue el [README del entorno local](../kafka-cdc/README.md) para arrancar, conectar y parar los servicios. Desde el equipo usa `localhost:19092` para Kafka y `localhost:18083` para Connect. Accede a PostgreSQL desde su contenedor. Registra el resultado real y no expongas servicios ni credenciales fuera del laboratorio.
3. Importa mediante `psql COPY` el CSV del relevo con cabecera y columnas `venta_id,fecha,comercio_id,comercio,zona_id,unidades,importe`, en ese orden, en `public.ventas`. Su esquema es `venta_id VARCHAR` clave primaria, `fecha DATE`, `comercio_id`, `comercio`, `zona_id`, `unidades int` e `importe numeric(12,2)`. Sigue el README para hacer accesible el CSV a la importación. Mantén intactos los originales y prepara el consumidor con esa misma instantánea como estado inicial. Registra el conector **después** de importar: emite por defecto un snapshot inicial en `turismo.public.ventas`. Identifica y descarta esos eventos de snapshot tras verificar que corresponden al mismo estado ya cargado; espera a que termine el snapshot y la captura esté activa antes de producir las operaciones de prueba.
4. Ejecuta **solo sobre los tres IDs anotados** en el relevo: inserta el ID nuevo, actualiza el ID existente elegido y borra el otro. Actualiza también el ID recién insertado para demostrar que dos cambios distintos de una venta no se descartan como duplicados. Usa valores válidos, dentro de la ventana y zona conocida; registra antes/después, orden y transacciones. No hagas un borrado o actualización sin condición por ID. Repetir el experimento exige restaurar explícitamente una copia inicial y reiniciar el estado de prueba; no repitas a ciegas las operaciones sobre el origen ya modificado.
5. Observa los eventos CDC reales en Kafka y persiste el estado resultante del consumidor. Guarda evidencias de insert, update y delete; distingue los eventos de borrado y posibles mensajes tombstone. No confundas enviar eventos inventados con capturar cambios de la base de datos.

## Contrato de eventos y procesamiento

Documenta el formato real emitido por el conector: clave, operación, `before`/`after`, identidad y posición de origen, versión y tratamiento de nulos. Entrega un contrato versionado como JSON Schema para un evento normalizado: ID no vacío, fecha válida, zona, unidades e importe decimal; para un borrado usa la clave o `before` y no exijas `after`. Valida estructura y tipos antes de aplicar; después aplica exactamente las reglas de calidad de ventas de la Parte 1 al calcular agregados. Conserva también filas estructuralmente válidas pero de calidad fallida en el estado para poder registrar y medir rechazos.

Inyecta por separado un mensaje de prueba con un campo obligatorio ausente o tipo incorrecto en un topic de pruebas, no en la tabla de ventas. Evidencia que se rechaza o envía a cuarentena con motivo, sin alterar el estado ni bloquear silenciosamente el flujo. Documenta cómo se diferencia de los eventos reales.

El consumidor debe ser idempotente ante relecturas del mismo topic: registra la identidad **topic/partición/offset** de cada registro Kafka procesado. `venta_id` identifica la entidad, **no el evento**: un insert y un update de la misma venta son cambios distintos. Esta identidad detecta la relectura de la misma copia, pero no una republicación del mismo cambio en otro offset o topic; no permite afirmar deduplicación completa ni exactamente una vez de extremo a extremo. Para ampliar esa garantía haría falta una identidad estable de origen que distinga todos los cambios. Persiste identidad procesada y cambio de estado de forma atómica; confirma offsets solo después de persistir. Un registro releído no debe volver a alterar el estado, mientras que dos cambios distintos del mismo ID sí deben aplicarse en orden.

## Particiones, orden, medida y recuperación

- Usa `venta_id` como clave de partición para mantener juntos los cambios de una misma venta; el topic dispone de **tres particiones**. Explica que el orden es por partición, no global, y que cambiar el número de particiones puede cambiar la asignación. Muestra clave, partición y offset de los eventos. No inventes un orden global entre IDs distintos.
- Mide un ensayo aislado: registra los recuentos al inicio y al final, número de eventos efectivamente aplicados y tiempo transcurrido entre inicio y fin del procesamiento; calcula eventos/segundo, tamaño de lote, número de particiones y condiciones de ejecución. Distingue eventos aplicados de duplicados y rechazos; no extrapoles el resultado a producción.
- Para probar recuperación, procesa al menos un cambio, detén el consumidor de forma controlada y anota estado y offset; produce otro cambio mientras está parado y reinicia con el mismo grupo y almacenamiento persistente. Comprueba que procesa el pendiente, no pierde cambios y que una relectura deliberada no duplica efectos. Documenta límites de tu prueba y qué ocurre si se pierde el estado local.
- Conserva registros básicos: arranque, partición/offset o identidad, operación, resultado aplicado/duplicado/rechazado y motivo del error. Evita volcar datos completos o secretos. Grafana, Kibana y Prometheus quedan fuera de esta práctica.

## Comparación con el lote

Tras aplicar los cambios, calcula de nuevo el batch desde la **copia actual del origen**, aplicando las mismas reglas, ventana `[2026-03-01, 2026-04-15)`, grano `(fecha, zona_id)` y medidas `n_ventas`, `unidades`, `importe` decimal de la Parte 1. Calcula el mismo agregado desde el estado del consumidor. Compara todas las claves de ambos resultados, incluidos grupos presentes en un solo lado, y muestra diferencias por medida: deben ser cero. No compares el streaming posterior a cambios con el batch inicial sin aplicarles los mismos cambios.

Incluye recuentos de filas originales, válidas y rechazadas por regla en ambos caminos; reconcilia también el estado por ID para detectar errores ocultos por sumas coincidentes. Si hay discrepancias, documenta diagnóstico y resultado real, sin declararlas resueltas sin evidencia. Las reservas y meteorología siguen siendo contexto inmutable: no multipliques ventas al unirlas.

## Entrega del segundo control

Añade al informe y al paquete de la Parte 1:

1. Diagrama desde snapshot/origen → CDC → Kafka → consumidor/estado → comparación batch; configuraciones sin secretos y comandos de ejecución y limpieza.
2. Manifiesto de hashes verificados, IDs y valores de prueba, eventos observados y prueba de deduplicación con dos cambios distintos para un mismo ID.
3. Contrato, prueba inválida y evidencia de cuarentena o rechazo; tablas de calidad y diferencias entre batch y streaming.
4. Clave y particiones, medición, reinicio controlado, logs básicos y limitaciones.
5. Plantilla CRISP-DM de la Parte 1 completada con objetivo, evidencia, CE y etapa para cada decisión, resultados y reflexión. Presenta salidas reales, no capturas propuestas como si fueran pruebas.

| Objetivo | Evidencia rastreable | CE evaluado en este control | Puntos |
|---|---|---|---:|
| Capturar y aplicar cambios | Eventos reales y estado persistido que no duplica efectos al releer | RA3.a, RA4.e | 2 |
| Validar y reconciliar | Contrato, prueba inválida y comparación batch/streaming | RA1.g, RA3.d | 2 |
| Justificar el diseño y probar la recuperación | Distribución por clave, medida y prueba de reinicio con logs | RA1.f, RA3.d | 1 |
| Documentar el experimento | Bitácora CRISP-DM con evidencias, decisiones y límites | RA1.e, RA3.e | 1 |
| **Total del segundo control** | | | **6** |

**Ampliación Airbyte en EC2:** voluntaria, sin penalización por no realizarla ni puntos adicionales sobre el máximo de 10. Requiere autorización y limpieza de recursos; no reemplaza la comparación ni el CDC de esta tarea.

# UD2 — Integración y calidad: Parte 1, lote

**Una única tarea, dos puntos de control:** esta parte prepara el lote y la [Parte 2](UD2_Practica_Integracion_Parte2_Kafka.md) continúa con CDC y Kafka. La calificación final conjunta es sobre **10 puntos**, no dos notas sobre 20. Trabaja con datos sintéticos; no incluyas credenciales en la entrega.

## El problema y el recorrido

Queremos comparar las ventas válidas por **fecha y zona** calculadas en lote con las obtenidas después de aplicar cambios. Las reservas aportan contexto por fecha y zona; no representan una relación individual con cada venta. Las fuentes son `ventas.csv`, `reservas.jsonl`, `meteo.csv` y `zonas.csv` del generador de la práctica Medallion.

Si es tu primera carga, prueba antes el [ejemplo mínimo con dlt y DuckDB](../../../ingesta-dlt/README.md).

1. Genera los datos una sola vez desde la raíz del repositorio:

   ```bash
   python ud02-almacenamiento-ingesta/05-recursos/practica-local-medallion/generar_datos_turismo.py
   ```

2. Conserva una copia inmutable de los cuatro archivos de `datos/practica_medallion/raw/` y sus hashes SHA-256. No vuelvas a generar datos en la Parte 2. Usa una carpeta de trabajo propia y registra rutas y comandos.
3. Carga las cuatro fuentes en DuckDB con dlt. Documenta dependencias, versiones, comandos y destino; conserva el código. Para una base reproducible utiliza **carga completa con reemplazo** en cada tabla, no append. Una clave primaria declarada por sí sola no convierte append en upsert. Ejecuta dos veces la carga sin modificar las fuentes y compara recuentos, sumas y duplicados. Esta prueba demuestra repetibilidad de esa carga completa, no incrementalidad ni tratamiento de cambios tardíos.
4. Inspecciona el esquema real. `reservas` tiene `reserva_id`, `fecha`, `alojamiento`, `zona_id`, `personas`, `ocupacion_pct` y `canal`: no tiene `comercio_id`, `cliente` ni `importe`. Calcula duplicados por ID, zonas desconocidas y las métricas de calidad de abajo antes de filtrar. El generador introduce importes negativos y algunas reservas con zona `Z99`.
5. Construye el resultado de lote y el paquete de relevo descritos a continuación. Guarda SQL, resultados y evidencia de las dos ejecuciones.

Como prueba incremental de este hito, trabaja en **otra tabla o base**, sin
modificar el relevo. Carga la instantánea inicial y después envía solo un
delta: una venta nueva y una corrección de un `venta_id` existente. Configura
esa carga con `write_disposition="merge"` y `primary_key="venta_id"`.
Conserva el resultado antes del delta, después de aplicarlo y tras repetirlo:
debe haber una fila más, la corrección debe aparecer y repetir el delta no
debe cambiar el resultado. Aquí se entrega un delta explícito; no se presupone
que dlt detecte correcciones basándose en la fecha de la venta.

## Calidad y agregación común

Ventana **[2026-03-01, 2026-04-15)**: inicio incluido y fin excluido. Para ventas, una fila es válida si tiene `venta_id` no vacío y único, fecha en la ventana, `zona_id` presente en el catálogo, `unidades` entre 0 y 500 inclusive e `importe` positivo. Rechaza todas las filas de un ID duplicado; informa de cada regla y de la intersección, sin sumar rechazos que puedan solaparse. Para reservas, informa de IDs duplicados, fechas fuera de ventana, personas no positivas y zonas desconocidas; excluye las filas que incumplan cualquiera de estas reglas de su agregado de contexto.

La comparación lote/streaming se limita a **ventas válidas**, con grano `(fecha, zona_id)`, medidas `n_ventas`, `unidades` e `importe`. Usa una representación decimal exacta para importes, no compares sumas flotantes directamente. Para evitar multiplicaciones, agrega primero ventas y reservas por separado a ese grano; comprueba unicidad de `zonas.zona_id` y `meteo.fecha` antes de unir los agregados al catálogo y a meteorología por fecha. Una zona con varias ventas y reservas no debe multiplicar sus medidas. Conserva ventas sin reservas con unión izquierda; el contexto ausente no invalida una venta. Compara los totales antes y después de unir y explica las reservas con zona desconocida.

Ejemplo de estructura SQL, adaptando nombres y tipos a las tablas cargadas y aplicando todas las reglas anteriores antes de agregar:

```sql
WITH ventas_dia AS (
  SELECT fecha, zona_id, COUNT(*) AS n_ventas,
         SUM(unidades) AS unidades, SUM(importe) AS importe
  FROM ventas_validas GROUP BY fecha, zona_id
), reservas_dia AS (
  SELECT fecha, zona_id, COUNT(*) AS n_reservas, SUM(personas) AS personas
  FROM reservas_validas GROUP BY fecha, zona_id
)
SELECT v.*, r.n_reservas, r.personas
FROM ventas_dia v LEFT JOIN reservas_dia r
  ON v.fecha = r.fecha AND v.zona_id = r.zona_id;
```

La ventana, reglas, grano y medidas son el **contrato de comparación** también para la Parte 2. Documenta cuántas filas pasan cada regla, porcentaje sobre filas originales y motivos de rechazo. No modifiques los originales para corregirlas.

## Relevo obligatorio a la Parte 2

Para el primer control, entrega el código de carga, las consultas, el informe
con la bitácora CRISP-DM y una carpeta `relevo/` con:

- Los cuatro originales y un manifiesto con SHA-256, rutas, versiones y ventana. El hash identifica los bytes, no demuestra por sí solo calidad.
- Una **instantánea inicial de todas las ventas**, incluidas las inválidas, en CSV con cabecera y columnas en este orden: `venta_id,fecha,comercio_id,comercio,zona_id,unidades,importe`. Documenta sus tipos; será el estado inicial del consumidor y del origen de cambios. Conserva también las fuentes de contexto.
- El resultado batch inicial de ventas válidas por fecha y zona y el agregado de reservas, en CSV o Parquet; SQL y métricas de calidad; prueba de unicidad y ausencia de fanout.
- Un manifiesto de ejecución con recuentos, sumas, hashes de los artefactos, orden de pasos y cómo reconstruirlos. Antes de continuar, verifica hashes y compara el agregado reconstruido con el entregado.

Para ensayar cambios en la Parte 2 selecciona y anota dos IDs existentes distintos (uno para actualizar y otro para borrar) y un ID nuevo que no exista (para insertar). Guarda los valores originales: no alteres el snapshot. La selección y las operaciones deben ser reproducibles.

## CRISP-DM y trazabilidad

Usa estas etapas como guía, no como una afirmación de que has entrenado un modelo: comprensión del negocio, comprensión de los datos, preparación, modelado (aquí, diseño del flujo y agregación), evaluación y despliegue (ejecución y relevo). En un único informe compartido entre ambas partes rellena una fila por objetivo:

| Objetivo | Etapa CRISP-DM | Hipótesis o decisión | Fuente y transformación | Evidencia verificable (archivo/consulta/resultado) | CE oficial | Resultado y siguiente paso |
|---|---|---|---|---|---|---|
| Comparar ventas por día y zona | Comprensión / preparación | … | … | … | RA1.c, RA3.a | … |

Incluye diagrama de linaje, resultados, incidencias, límites y reflexión. En la Parte 2 completa la misma tabla con cambios, evaluación y recuperación.

## Evaluación conjunta: objetivos → evidencia → CE oficial → puntos

Los CE son los del módulo 5074 en `00-planificacion/SistemasDeBIG_DATA-RAs_CE.md`; la actividad aporta evidencias parciales, no acredita por sí sola el CE completo. Los puntos son de la tarea, no una ponderación oficial de los CE. Primer control: máximo 4; segundo: máximo 6; **total máximo 10**. Se valora el grado de cumplimiento de cada fila, también si es parcial.

| Control y objetivo | Evidencia | CE oficial relacionado | Etapa CRISP-DM | Máximo |
|---|---|---|---|---:|
| 1. Definir problema y fuentes | Objetivo, ventana, grano, inventario y trazabilidad | RA1.c: combinar fuentes y tipos; RA1.e: objetivos y organización | Comprensión negocio/datos | 0,5 |
| 1. Integrar sin fanout | SQL, unicidad y reconciliación de totales | RA1.c; RA1.d: construir y relacionar datos complejos | Preparación/modelado | 1 |
| 1. Calidad e incrementalidad | Reglas, métricas, rechazos y delta con inserción, corrección y reejecución | RA1.g: coste y calidad; RA3.d: gestión eficiente y segura | Preparación/evaluación | 1,5 |
| 1. Preparar relevo | Snapshot, hashes, agregado e instrucciones reproducibles | RA3.a: extraer y almacenar diversas fuentes | Despliegue | 1 |
| 2. Capturar y aplicar cambios | Eventos, identidad y estado persistido | RA3.a; RA4.e: programar y procesar automáticamente | Preparación/despliegue | 2 |
| 2. Comparar y validar | Reconciliación, calidad, contrato y prueba inválida | RA1.g; RA3.d | Evaluación | 2 |
| 2. Particiones, medida y recuperación | Clave, orden, rendimiento, reinicio y registros | RA1.f: seleccionar e integrar sistemas; RA3.d | Modelado/evaluación | 1 |
| 2. Informe y trazabilidad | CRISP-DM, decisiones, límites y reflexión | RA1.e; RA3.e: habilidades científicas | Todas | 1 |

Airbyte en EC2 es una ampliación **voluntaria** para comparar herramientas: no sustituye los controles obligatorios, no penaliza omitirla y no añade puntos por encima de 10. Cualquier ejecución en nube requiere autorización y limpieza de recursos.

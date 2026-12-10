# Herramientas modernas de integración y transferencia de datos: dlt, Debezium y Kafka

> **Alcance de la unidad:** la práctica local de UD2 se hace con **dlt** y
> **DuckDB** (Parte 1) y, como continuación, con **Kafka**, **Debezium** y
> **Kafka Connect** (Parte 2). **Airbyte** se presenta como plataforma de
> integración conceptual y como ampliación opcional sobre servidor (EC2);
> no forma parte de la ruta principal ni de la práctica local. La infraestructura
> y los ejemplos de Airbyte no se presuponen disponibles en el aula.

## 📘 Introducción a la integración y transferencia de datos en sistemas Big Data

En cualquier sistema de Big Data, los datos no se encuentran de forma natural dentro del *data lake* o del sistema analítico: deben **llegar desde múltiples orígenes**, a menudo heterogéneos, distribuidos y con distintas velocidades de generación.
A este proceso global lo llamamos **integración y transferencia de datos**, y constituye una de las fases más críticas de toda arquitectura Big Data.

En este contexto, la ingesta y la integración son mucho más que mover ficheros:
implican garantizar que los datos que llegan al sistema son **completos, consistentes, actualizados y utilizables**.

---

## 🧩 1. ¿Qué significa *integrar* datos?

La **integración de datos** es el proceso mediante el cual combinamos, unificamos o reconciliamos datos procedentes de varias fuentes con el objetivo de obtener una visión coherente y homogénea.

Las fuentes pueden incluir:
* bases de datos transaccionales (OLTP)
* APIs REST
* archivos CSV, JSON, Parquet
* aplicaciones SaaS (CRM, ERP, analítica web…)
* sensores IoT o logs de sistemas

Integrar datos no significa únicamente copiarlos:
implica **alinear sus estructuras, formatos, significados y tiempos**, y prepararlos para análisis posterior.

### Objetivos clave de la integración:
* Unificar información fragmentada.
* Convertir datos heterogéneos en un formato común.
* Resolver inconsistencias y duplicados.
* Facilitar análisis posteriores (Spark, Pandas, ML…).
* Mantener una versión actualizada y coherente de los datos.

---

## 🔄 2. ¿Qué significa *transferir* datos?

La **transferencia de datos** consiste en mover los datos desde su ubicación original hasta un lugar donde puedan almacenarse y procesarse (normalmente un *data lake*, un *warehouse* o un motor de streaming).

Esta transferencia puede adoptar varias modalidades:

### **A) Batch**
* Los datos se copian por lotes (cada noche, cada hora…).
* Adecuado cuando el tiempo real no es necesario.
* Ejemplo: exportar cada día la tabla de ventas.

### **B) Incremental**
* Solo se transfieren los registros nuevos o modificados desde la última sincronización.
* Reduce costes y volumen de datos.
* Ejemplo: columnas `updated_at` o `created_at`.

### **C) CDC (Change Data Capture)**
* Se capturan los cambios en tiempo real desde los logs internos de la BD.
* Refleja **insert, update, delete** sin recargar la tabla completa.
* Ideal para sincronización continua.

### **D) Streaming**
* Flujo constante de datos: logs, métricas, eventos, IoT, clics…
* Requiere una plataforma capaz de manejar grandes volúmenes en tiempo real.

---

## 🌐 3. ¿Cómo encajan la integración y la transferencia en una arquitectura Big Data?

En un sistema moderno de Big Data, el flujo general suele ser:

```
      Origen de datos
 (BD, API, SaaS, ficheros, IoT)
              │
              ▼
      Transferencia / Ingesta
 (batch, incremental, CDC, streaming)
              │
              ▼
        Data Lake / S3
    (raw → staged → curated)
              │
              ▼
        Procesamiento
  (Spark, Flink, Pandas, ML)
              │
              ▼
         Consumo analítico
     (dashboards, modelos, apps)
```

La **integración** garantiza la coherencia de los datos.
La **transferencia** garantiza que los datos llegan al lugar adecuado en el momento adecuado.

Ambas conforman el **pipeline de datos** que es la base de toda arquitectura Big Data moderna.

---

## ⚙️ 4. ¿Qué retos existen en la integración y transferencia?

1. **Heterogeneidad de formatos**: SQL, CSV, JSON, APIs REST, logs, binarios…
2. **Velocidades distintas**: algunos orígenes generan datos a diario, otros cada segundo.
3. **Volumen elevado**: transferir millones de filas requiere herramientas escalables.
4. **Consistencia y calidad**: evitar duplicados, inconsistencias temporales o registros corruptos.
5. **Trazabilidad y auditoría**: saber *cuándo* y *cómo* se movieron los datos.
6. **Seguridad y privacidad**: especialmente relevante en datos personales (RGPD).

---

## 💡 5. ¿Por qué necesitamos herramientas específicas?

En los primeros sistemas Big Data basados en Hadoop eran habituales herramientas como **Sqoop** y **Flume** para mover datos entre bases de datos relacionales, HDFS y sistemas de logs. Sin embargo, estos proyectos han quedado prácticamente **obsoletos** y han sido sustituidos por soluciones más modernas.

En la práctica actual, la integración de datos se apoya en tres grandes piezas:

- **dlt**: librería Python para construir pipelines ELT de forma programática. Es la **herramienta principal de la práctica local** de UD2.
- **Debezium**: captura de cambios en bases de datos relacionales (**CDC, Change Data Capture**) en tiempo (casi) real.
- **Kafka + Kafka Connect**: plataforma de *streaming* y eventos que permite recibir, distribuir y persistir flujos de datos de alta velocidad.

No son componentes intercambiables: un mismo sistema puede combinar ingesta ELT,
captura de cambios y transporte de eventos.

> **Airbyte** se presenta como plataforma de integración conceptual y como
> ampliación opcional sobre servidor (EC2). No forma parte de la ruta
> principal ni de la práctica local; la ingesta local se hace con **dlt**.

---

## 🎨 Diagramas conceptuales

### Diagrama general — Integración y transferencia de datos

```mermaid
flowchart LR
    A[Fuentes de datos<br/>(BD, APIs, SaaS, CSV, IoT)] --> B[Ingesta y transferencia<br/>(Batch, Incremental, CDC, Streaming)]
    B --> C[Data Lake / Almacenamiento<br/>(RAW / STAGED / CURATED)]
    C --> D[Procesamiento<br/>(Spark, Flink, Pandas, ML)]
    D --> E[Consumo analítico<br/>(Dashboards, Informes, Modelos)]
```

### Modos de transferencia — Diagrama comparativo

```mermaid
flowchart TB
    A[Transferencia de datos] --> B1[Batch<br/>Procesamiento por lotes]
    A --> B2[Incremental<br/>Solo datos nuevos o modificados]
    A --> B3[CDC<br/>Captura de cambios en tiempo real]
    A --> B4[Streaming<br/>Flujo continuo de eventos]

    B1 --> C1[Ejemplo: copiar tabla diaria]
    B2 --> C2[Ejemplo: usar columna updated_at]
    B3 --> C3[Ejemplo: Debezium / Confluent CDC]
    B4 --> C4[Ejemplo: Kafka / IoT / logs]
```

---

# PARTE 1 — Integración local con dlt

> Esta parte es la **práctica principal** de UD2. Se trabaja en local con Python,
> dlt y DuckDB, sin infraestructura de servidor.

## 6. ¿Qué es dlt?

**dlt** (data load tool) es una librería Python *open-source* que permite definir
pipelines ELT de forma programática. El pipeline se escribe en Python, se ejecuta
localmente y puede cargar datos desde CSV, JSON, APIs, bases de datos, etc.

*Requisito:* `pip install dlt duckdb` (o el entorno Conda `sbd-lab`).

### 6.1. Pipeline de ingesta

Un recurso dlt es una función generadora decorada con `@dlt.resource`, que declara
una `primary_key` para identificar la entidad; por sí sola no evita duplicados en append:

```python
import dlt
import csv
import pathlib

@dlt.resource(name="ventas", primary_key="venta_id")
def ventas_csv(file_path="datos/practica_medallion/raw/ventas.csv"):
    path = pathlib.Path(file_path)
    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            yield {
                "venta_id": row["venta_id"],
                "fecha": row["fecha"],
                "comercio_id": row["comercio_id"],
                "comercio": row["comercio"],
                "zona_id": row["zona_id"],
                "unidades": int(row["unidades"]),
                "importe": float(row["importe"]),
            }
```

El pipeline se define con `dlt.pipeline(...)` indicando destino (`duckdb`) y
dataset (`bronze`):

```python
pipeline = dlt.pipeline(
    pipeline_name="ingesta_medallion",
    destination="duckdb",
    dataset_name="bronze",
)
info = pipeline.run([ventas_csv(), reservas_jsonl(), meteo_csv(), zonas_csv()])
```

### 6.2. Carga incremental

La práctica separa una carga completa con reemplazo, ejecutada dos veces, de
una prueba incremental en otra tabla: un delta explícito con una venta nueva y
una corrección, usando `merge` y `primary_key="venta_id"`. Repetir el delta no
debe cambiar el resultado. Una fecha de venta no detecta por sí sola correcciones.

### 6.3. Integración (join) en DuckDB

Aplica las reglas de calidad antes de agregar ventas y reservas por separado a
`(fecha, zona_id)`. Une después ambos agregados por fecha y zona; comprueba la
unicidad del catálogo de zonas y de meteorología por fecha antes de unirlos.
Las reservas no tienen `comercio_id`, `cliente` ni `importe`. Compara los totales
antes y después de las uniones para detectar multiplicaciones (fanout).

### 6.4. Reglas de calidad

La ventana es `[2026-03-01, 2026-04-15)`. Para ventas exige ID no vacío y único,
fecha en ventana, zona conocida, unidades entre 0 y 500 e importe positivo; rechaza
todas las filas de un ID duplicado. Para reservas comprueba ID, fecha, personas
y zona según la tarea. Mide los rechazos por regla y sus intersecciones.

### 6.5. Repetibilidad e idempotencia

Comprueba recuentos, sumas y duplicados tras repetir la carga completa. En la
prueba aislada del delta, verifica inserción, corrección y reejecución. Declarar
`primary_key` o un cursor incremental no garantiza por sí solo evitar duplicados.

### 6.6. Ampliación opcional

Prueba a cargar los mismos datos cambiando el destino a `postgres` en lugar de
`duckdb` (requiere PostgreSQL corriendo). El mismo código, distinto destino:
dlt soporta PostgreSQL, BigQuery, Snowflake, Databricks y más.

---

# PARTE 2 — Streaming y CDC con Kafka

> Esta parte es **continuación** de la unidad: Debezium, Kafka y Kafka Connect
> para captura de cambios y streaming. Airbyte se menciona como plataforma
> conceptual y ampliación opcional sobre servidor (EC2).

## 7. Debezium: captura de cambios (CDC)

### 7.1. ¿Qué es CDC?

Cuando trabajamos con bases de datos relacionales en producción, no basta con
copiar la tabla completa de vez en cuando. Queremos saber **qué filas se han
insertado**, **qué filas se han actualizado** y **qué filas se han borrado**, y
hacerlo en tiempo (casi) real, sin lanzar consultas pesadas ni bloquear la base
de datos. A esto se le llama **Change Data Capture (CDC)**.

### 7.2. ¿Qué hace Debezium?

**Debezium** es una plataforma *open-source* diseñada para CDC. En lugar de leer
las tablas directamente, se conecta a los **logs internos** de la base de datos
(binlog, WAL, etc.) y convierte cada cambio en un evento:

* inserción → evento «create»
* actualización → evento «update»
* borrado → evento «delete»

Normalmente Debezium se despliega junto a **Kafka Connect**, de forma que:

1. La base de datos genera sus logs internos (no hace falta modificar la aplicación).
2. Debezium lee esos logs y los envía a Kafka.
3. Cada tabla monitorizada se convierte en un *topic* de Kafka donde van llegando los cambios.

### 7.3. Ejemplo conceptual

Supongamos una tabla `pedidos` en PostgreSQL:

```sql
CREATE TABLE pedidos (
  id          SERIAL PRIMARY KEY,
  cliente_id  INTEGER NOT NULL,
  fecha       TIMESTAMP NOT NULL DEFAULT NOW(),
  total       NUMERIC(10,2) NOT NULL
);
```

Con Debezium configurado, aparece un mensaje en el *topic* `dbserver1.public.pedidos`
por cada cambio. Un ejemplo simplificado de mensaje (JSON abreviado):

```json
{
  "op": "u",
  "before": {"id": 10, "total": 50.00},
  "after":  {"id": 10, "total": 60.00},
  "ts_ms": 1731500000000
}
```

Estos mensajes pueden consumirse después desde Spark, Flink u otra herramienta para
actualizar vistas analíticas, dashboards, etc.

---

## 8. Kafka y Kafka Connect: *streaming* de eventos

### 8.1. Kafka como «bus de datos» en tiempo real

**Apache Kafka** es una plataforma de *streaming* distribuida que permite:

* Recibir datos (*producers*).
* Almacenarlos de forma distribuida (en *topics*).
* Servirlos a múltiples consumidores (*consumers*) en paralelo.

Se utiliza para logs de aplicaciones, eventos de usuarios, métricas de sistemas,
integraciones entre microservicios y como «tubería» central donde Debezium y otras
herramientas envían sus datos.

### 8.2. Conceptos básicos

* **Topic**: «canal» donde se publican mensajes (por ejemplo, `ventas`, `logs_servidor`).
* **Partition**: subdivisión de un topic para paralelizar la lectura/escritura.
* **Producer**: servicio que envía mensajes a un topic.
* **Consumer**: servicio que lee mensajes de un topic.
* **Broker**: servidor Kafka que almacena y sirve los datos.

### 8.3. Kafka Connect

**Kafka Connect** es un componente de Kafka que simplifica la tarea de:

* leer datos de una fuente externa → topic Kafka (conectores *source*),
* enviar datos desde un topic Kafka → sistema externo (conectores *sink*).

Ejemplos de conectores *sink* habituales: sink a S3/RustFS (para *data lake*),
sink a Elasticsearch/OpenSearch (para búsqueda y dashboards), sink a bases SQL de
apoyo (para vistas materializadas).

---

## 9. RustFS: almacenamiento de objetos S3-compatible (opcional)

**RustFS** es un servidor de almacenamiento de objetos compatible con la API de
Amazon S3, escrito en Rust. Se utiliza como alternativa local a MinIO, cuyo
repositorio quedó archivado en 2026.

* Para simular un **data lake** (zona RAW / STAGED / CURATED).
* Para almacenar **ficheros Parquet**, **CSV**, **JSON**, logs…
* Para probar pipelines sin necesidad de usar AWS.

En clase: sin cuenta cloud, un solo contenedor Docker. Compatible con los
conectores modernos.

---

## 10. ZooKeeper y KRaft

Tradicionalmente, Kafka dependía de un sistema externo llamado **Zookeeper**,
cuyo cometido es mantener información de estado de los brokers, coordinar
controladores, elegir líderes para particiones y almacenar metadatos de
configuración.

En Kafka moderno, **KRaft** gestiona los metadatos sin ZooKeeper. Apache Kafka
4.0 eliminó el modo ZooKeeper. Para prácticas locales nuevas, usar Kafka en modo
KRaft (sin ZooKeeper) o un Kafka gestionado en cloud.

---

## 11. Ejemplo didáctico: productor Kafka en Python

Suponiendo que tenemos un broker Kafka accesible (local o en la nube), podemos
enviar mensajes desde Python usando `kafka-python` o `confluent-kafka`. Ejemplo
simplificado:

```python
from kafka import KafkaProducer
import json
from datetime import datetime

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

evento = {
    "cliente_id": 123,
    "producto_id": 45,
    "cantidad": 2,
    "timestamp": datetime.utcnow().isoformat()
}

producer.send("ventas", value=evento)
producer.flush()
```

Este código envía un mensaje JSON al topic `ventas`. En una práctica, otro script
(o un notebook) podría leer estos eventos y contarlos, agruparlos, etc.

---

## 12. Esquema de integración completo

Un flujo moderno de integración podría ser:

Como ejemplo conceptual, no como arquitectura obligatoria del laboratorio:

1. **dlt** copia tablas «lentas» (maestros, catálogos) desde PostgreSQL a RustFS/S3.
2. **Debezium** captura los cambios en las tablas transaccionales (pedidos, pagos) y los envía a Kafka.
3. **Kafka Connect** vuelca esos eventos a otra base de datos o a un *data lake* en tiempo real.
4. **Spark** o **Flink** consumen los datos de Kafka para construir vistas analíticas o modelos de ML.

Gráficamente:

```
PostgreSQL  ──(dlt batch)──▶  RustFS (data lake)
      │
      └─(Debezium CDC)──▶ Kafka ──(Connect sink)──▶ RustFS / DW / Elastic
```

---

## 13. Otras herramientas: Airbyte (conceptual / ampliación)

**Airbyte** es una plataforma de integración de datos (*data integration*) que
permite mover datos desde muy diversos orígenes hasta un destino, utilizando
conectores ya preparados. Se puede usar en dos modalidades:

- **Airbyte OSS**: versión que puede desplegarse en infraestructura propia (servidor).
- **Airbyte Cloud**: servicio gestionado en la nube.

### Componentes básicos
- **Source (origen)**: de dónde vienen los datos (PostgreSQL, MySQL, API REST, fichero CSV en S3…).
- **Destination (destino)**: dónde se escriben los datos (RustFS/S3, BigQuery, Snowflake, PostgreSQL…).
- **Connection (conexión)**: une un source con un destino y define qué tablas/streams se copian, el modo de sincronización (completo, incremental) y la frecuencia.

### Caso de uso típico
Imaginemos un sistema transaccional en PostgreSQL con una tabla `ventas`. Queremos
copiarla periódicamente a un *data lake* en formato Parquet:
- **Source**: conector PostgreSQL.
- **Destination**: conector S3/RustFS en modo Parquet.
- **Connection**: sincronización incremental diaria.

> **Nota:** Airbyte es una **ampliación opcional** (servidor EC2), no la
> ruta principal. La ingesta local de UD2 se hace con **dlt**. Airbyte destaca por
> la cantidad de conectores (orígenes y destinos) que ofrece.

---

## 14. Actividad práctica

La actividad es una única tarea con dos controles y calificación conjunta sobre 10:

1. [Parte 1: lote con dlt y DuckDB](../03-practicas/Tareas/005/00-Integracion_y_calidad/UD2_Practica_Integracion_Parte1_dlt.md): calidad, agregación sin fanout y paquete de relevo con snapshot y hashes.
2. [Parte 2: cambios y Kafka](../03-practicas/Tareas/005/00-Integracion_y_calidad/UD2_Practica_Integracion_Parte2_Kafka.md): reutiliza el relevo, captura cambios reales, persiste el estado y lo reconcilia por ID y por agregado con el batch actualizado. Mantiene ventana, reglas, grano y medidas de la Parte 1.

Airbyte en EC2 es una ampliación voluntaria; RustFS no es requisito del laboratorio.

---

## 15. Resumen

- **Integración**: unificar datos heterogéneos en una visión coherente.
- **Transferencia**: mover datos al lugar adecuado en el momento adecuado.
- **Parte 1 (local)**: **dlt** (ingesta ELT, incremental, calidad, idempotencia) + DuckDB.
- **Parte 2 (continuación)**: **Debezium** (CDC), **Kafka** (streaming), **Kafka Connect** y estado persistido del consumidor.
- **Ampliación (opcional)**: **Airbyte** sobre servidor (EC2). Destaca por la cantidad de conectores.
- La elección depende del tipo de datos, la velocidad y la infraestructura disponible.
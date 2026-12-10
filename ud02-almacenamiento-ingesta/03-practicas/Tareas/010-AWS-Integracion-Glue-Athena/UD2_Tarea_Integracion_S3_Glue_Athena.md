# UD2 — Integración en AWS: S3 + Glue Data Catalog + Athena

**Resultado:** reproducirás en AWS, sobre tu copia del relevo de la [Parte 1](../005/00-Integracion_y_calidad/UD2_Practica_Integracion_Parte1_dlt.md), la misma integración por **fecha y zona** ya calculada en local: tres tablas externas en Glue Data Catalog sobre ficheros en S3, dos vistas preagregadas (`ventas_dia`, `reservas_dia`) y una vista integrada sin multiplicar filas, con su reconciliación antes/después de unir. Esta tarea continúa la Parte 1; **no** sustituye el trabajo local con dlt/DuckDB ni la Parte 2 (CDC/Kafka).

**Tiempo estimado:** 2,5–3 horas (incluida la limpieza). Si una comprobación obligatoria falla y no sabes resolverla, para y anota el error en vez de ampliar permisos.

## Ruta rápida

1. Elige tu `<RUN>` único y tu `<PREFIX>` propio dentro del bucket indicado por el profesor (sección 4, paso 2). No toques ningún otro prefijo.
2. Calcula el SHA-256 de `ventas.csv`, `reservas.jsonl` y `zonas.csv` de tu relevo y anótalo.
3. Sube exactamente esos tres ficheros a `input/ventas/`, `input/reservas/` e `input/zonas/` de tu prefijo (CloudShell o consola), uno por carpeta.
4. En Athena (`us-east-1`, grupo `primary`, motor 3, catálogo `AwsDataCatalog`) crea tu base `piloto_sbd_<unique>`, las tres tablas externas y ejecuta los controles previos.
5. Crea las vistas `ventas_dia`, `reservas_dia` e `integrado` (preagregación independiente + `LEFT JOIN`) y la consulta de reconciliación.
6. Guarda la evidencia (IDs de consulta, bytes escaneados, recuentos y totales) y limpia: `DROP` de vistas/tablas/base y borrado **solo** de tu prefijo, verificado vacío.

> **Avisos obligatorios**
>
> - Trabaja **solo en tu prefijo aislado** dentro del bucket privado que indique el profesor. Nunca hagas público un bucket ni sus objetos.
> - Datos **sintéticos** del relevo. No subas credenciales, secretos ni datos personales; no los incluyas en evidencias ni capturas.
> - Si aparece `AccessDenied` (o cualquier permiso denegado): **para**, anota la operación exacta y el mensaje, y avisa al profesor. No amplíes políticas por tu cuenta ni cambies a un grupo de trabajo compartido.
> - Los resultados de Athena van a `athena-results/` de **tu** prefijo, **fuera** de `input/`. Nunca uses `input/` como ubicación de resultados.

| Marcador | Significado | Ejemplo |
|---|---|---|
| `<BUCKET>` | Bucket privado indicado por el profesor para esta práctica | `dwes-2627-demo` |
| `<PREFIX>` | Tu ruta aislada, única por alumno/equipo y ejecución (sin barra final) | `ud02-sbd/jmsa-2411` |
| `<RUN>` | Identificador único de tu ejecución, dentro de `<PREFIX>` si el profesor lo usa así; si no, `<PREFIX>` ya lo incluye y `<RUN>` es solo tu sufijo | `jmsa-2411` |
| `<DB>` | Base exclusiva del catálogo: `piloto_sbd_<unique>` (solo minúsculas, dígitos y guion bajo) | `piloto_sbd_jmsa2411` |

Antes de ejecutar cualquier SQL o comando `aws`, sustituye **todos** los marcadores por tus valores. No reutilices la base ni el prefijo de otra persona, ni los del ensayo docente.

## 1. RA/CE y trazabilidad (evidencia parcial)

Esta tarea aporta **evidencias parciales** de los CE indicados; no acredita por sí sola el CE completo. Los puntos son de esta tarea de aula, no una ponderación oficial de los CE.

| Objetivo de esta tarea | Evidencia entregable | CE relacionado | Etapa | Puntos |
|---|---|---|---|---:|
| Preparar y comprobar el entorno (región, workgroup, prefijo propio, permisos efectivos) sin ampliar permisos | Registro de región/workgroup/motor/catálogo, lista de permisos comprobados y resultado de `SELECT 1` + `COUNT(*)` | RA3.d: gestión eficiente y segura de los recursos | Preparación | 1 |
| Subir el relevo a S3 y registrarlo en Glue Data Catalog como tablas externas | SHA-256 propios, comandos de subida, DDL ejecutado y recuentos por tabla | RA3.a: extraer y almacenar diversas fuentes; RA1.c: combinar fuentes y tipos | Preparación | 2 |
| Integrar sin fanout: vistas preagregadas por fecha+zona y unión izquierda | SQL de `ventas_dia`, `reservas_dia` e `integrado` y salida ordenada por clave | RA1.c; RA3.a | Modelado | 3 |
| Reconciliar y controlar la calidad: unicidad de `zonas`, zonas desconocidas, totales antes/después | Salida de los controles previos y de la reconciliación, con interpretación | RA1.c; RA3.d | Evaluación | 2 |
| Trazar la ejecución y limpiar los recursos creados | Manifiesto (IDs de consulta, bytes escaneados, hashes, rutas), `DROP` y verificación de prefijo vacío | RA3.a; RA3.d | Despliegue | 2 |

## 2. Apartado «Cuenta real» — NO hacer en Learner Lab

> **⚠ APARTADO «CUENTA REAL» — Contexto.** Todo lo de esta sección describe lo que haría un administrador en una cuenta AWS real. **En Learner Lab NO debes crear roles, ni adjuntar ni editar políticas IAM, ni crear workgroups.** El rol y el workgroup `primary` ya vienen dados; tu trabajo allí es **comprobar** que funcionan (paso 5 de la sección 4). Si una comprobación falla, se para y se registra el error.

En una cuenta real, el orden correcto es: primero autorizar región, presupuesto y tiempo; después preparar identidad y workgroup; por último, ejecutar la práctica con la identidad del alumnado.

### 2.1 Rol IAM y políticas de mínimo privilegio (administrador)

Crear el rol solo si no existe uno adecuado ya delimitado para la práctica (no hace falta un rol nuevo por práctica). Se adjuntan al rol **políticas basadas en identidad** de mínimo privilegio, con alcance limitado a los recursos de esta tarea:

| Capa | Acciones (resumen) | Alcance |
|---|---|---|
| Ejecución Athena | `athena:GetWorkGroup`, `athena:StartQueryExecution`, `athena:GetQueryExecution`, `athena:GetQueryResults`, `athena:StopQueryExecution` | Solo el workgroup autorizado de la práctica |
| Glue Data Catalog | Consultar base/tablas/vistas; crear la base `<DB>` y los metadatos de las tres fuentes si lo hace el alumnado; borrarlos al cerrar si se autoriza | Base del equipo y sus tablas/vistas del catálogo de la cuenta (incluidos los recursos antecesores del catálogo que exija el servicio) |
| S3 — entradas (`input/`) | `s3:GetBucketLocation`, `s3:ListBucket`, `s3:GetObject`; `s3:PutObject` solo si el alumnado sube las fuentes | `s3://<BUCKET>/<PREFIX>/input/*`, sin escritura en otros prefijos |
| S3 — resultados (`athena-results/`) | `s3:GetBucketLocation`, `s3:ListBucket`, `s3:PutObject`, `s3:GetObject`; `s3:DeleteObject` **solo** para la limpieza autorizada al cerrar | `s3://<BUCKET>/<PREFIX>/athena-results/*` |

Notas:

- `s3:ListBucket` se concede a nivel de bucket y se delimita el prefijo con la condición `s3:prefix` correspondiente a tu `input/` y a tu `athena-results/`; los permisos de objeto (`Get/Put/DeleteObject`) van separados, solo sobre esos prefijos. Los nombres exactos de acciones y recursos se validan en la documentación oficial de Athena, Glue y S3 antes de adjuntar ninguna política.
- Si el catálogo está gobernado por **Lake Formation**, el administrador comprueba y concede además los permisos de catálogo y de datos que esa configuración exija, sobre la base `<DB>` y sus tablas. Sin esos permisos, las consultas fallan aunque IAM permita Athena y S3.
- **`iam:PassRole` queda fuera de este recorrido.** Solo sería necesario para lanzar un job de **Glue ETL** (sección 7: no forma parte de esta tarea). No lo concedas para ejecutar SQL en Athena con `AwsDataCatalog` ni en Learner Lab.

### 2.2 Workgroup de Athena (administrador o docente)

1. **Administración → Grupos de trabajo → Crear grupo de trabajo**, con un nombre exclusivo (p. ej. `sbd-integracion-<equipo>`). Tipo **Athena SQL**, motor **3** si está disponible y autenticación **IAM**.
2. Almacenamiento de resultados en **Amazon S3**: `s3://<BUCKET>/<PREFIX>/athena-results/` (nunca `input/`). Mantén el cifrado que indique el responsable; si se usa KMS, comprueba los permisos sobre la clave antes de lanzar consultas.
3. **Override client-side settings** activado en el grupo dedicado, para fijar la ubicación de resultados y que ninguna sesión la sobrescriba. En **Execution controls → Edit controls**, límite por consulta de datos escaneados (p. ej. **10 MB por consulta** para este lote pequeño, si el entorno lo permite). Ojo: el límite es por consulta, no un presupuesto global.
4. Guardar y anotar: nombre del grupo, versión del motor, ruta S3 efectiva y límite. Crear el grupo **no** da por sí solo acceso a Athena, S3 ni Glue: hacen falta también las políticas del rol (2.1).

> **En Learner Lab:** usa el workgroup **`primary`** ya existente (motor 3), con catálogo **`AwsDataCatalog`** y la ubicación de resultados que el entorno imponga. No crees otro grupo ni cambies `primary`. Si `primary` impone una ubicación distinta de tu `athena-results/`, **para** y consulta al profesor antes de ejecutar consultas (paso 6).

## 3. Contexto de los datos (relevo de la Parte 1)

La ventana de análisis es **[2026-03-01, 2026-04-15)**: inicio incluido, fin excluido. El grano de comparación es **`(fecha, zona_id)`** con las medidas `n_ventas`, `unidades` e `importe` de ventas y el contexto `n_reservas`/`personas` de reservas. Las reservas **no** identifican ventas individuales: se agregan por separado y después se unen con `LEFT JOIN`, para no multiplicar ventas.

Fuentes de esta tarea (las tres del relevo, ya calculadas en la Parte 1):

| Fichero | Contenido | Tabla externa |
|---|---|---|
| `ventas.csv` | Ventas con cabecera: `venta_id,fecha,comercio_id,comercio,zona_id,unidades,importe` | `ventas` (OpenCSVSerde, saltar cabecera) |
| `reservas.jsonl` | Reservas, un objeto JSON por línea: `reserva_id,fecha,alojamiento,zona_id,personas,ocupacion_pct,canal` | `reservas` (JsonSerDe) |
| `zonas.csv` | Catálogo de zonas con cabecera: `zona_id,zona,tipo_zona` | `zonas` (OpenCSVSerde, saltar cabecera) |

No incluyas `meteo.csv` ni ningún fichero adicional en esta tarea. **No regeneres** los datos: trabaja sobre la copia inmutable del relevo y conserva sus SHA-256. Si tus hashes difieren de los de referencia, tus recuentos esperados también diferirán: recomputa tus propios valores a partir de **tus** hashes (sección 4, paso 12).

**Referencia seed-42 (solo si tus hashes coinciden con la copia de referencia):** 223 ventas originales, **219 válidas**, **194 grupos** fecha/zona e importe **86030.01** antes y después de unir; 361 reservas originales, **353 válidas** y **8 con zona desconocida**. Comprueba primero tus hashes; no copies estos números como resultado si tus ficheros no son los mismos bytes.

## 4. Pasos de laboratorio (en orden)

### Paso 1 — Arranca el laboratorio y fija la región

1. Inicia tu sesión de **Learner Lab** y confirma que la región es **`us-east-1`** (selector de región de la consola). Si no puedes fijarla, para y avisa al profesor.
2. Anota en tu manifiesto: fecha, `<BUCKET>` dado por el profesor, tu `<PREFIX>`/`<RUN>`, tu `<DB>`, región y workgroup.

### Paso 2 — Elige tu prefijo y tu base (unicidad obligatoria)

1. `<PREFIX>`: ruta exclusiva tuya dentro del bucket, p. ej. `ud02-sbd/<iniciales>-<RUN>` con `<RUN>` único (iniciales + fecha o sufijo aleatorio).
2. `<DB>`: `piloto_sbd_<unique>` con el mismo sufijo único (solo minúsculas, dígitos y guion bajo). No reutilices una base existente ni la del ensayo docente.
3. Comprueba que tu prefijo está vacío antes de subir nada (paso 4). Si contiene objetos ajenos, **para**: no borres nada que no sea tuyo.

### Paso 3 — Prepara los ficheros del relevo y calcula sus hashes

1. Sitúate en la carpeta de tu relevo de la Parte 1 y localiza exactamente `ventas.csv`, `reservas.jsonl` y `zonas.csv`. No modifiques estos originales.
2. Calcula y guarda los hashes:

   ```bash
   sha256sum ventas.csv reservas.jsonl zonas.csv
   ```

3. Anota los tres hashes en tu manifiesto. Son la identidad de tus bytes: si luego subes otra copia, los recuentos de control deben recalcularse.

### Paso 4 — Comprueba tu prefijo en S3 (consola o CloudShell)

En CloudShell:

```bash
aws s3 ls s3://<BUCKET>/<PREFIX>/
```

- Si devuelve vacío (o no existe todavía el prefijo), continúa.
- Si ves objetos que no son tuyos, **para** y avisa al profesor.

### Paso 5 — Comprueba permisos y workgroup antes de crear nada

1. Abre la consola de **Athena**, selecciona el grupo **`primary`** y el motor **3**.
2. Selecciona el catálogo **`AwsDataCatalog`** en el editor.
3. Ejecuta `SELECT 1` y comprueba que la consulta figura en `primary` y que su resultado queda fuera de `input/` (en la ubicación de resultados efectiva del grupo). Anota grupo, motor, ubicación efectiva e ID de la consulta.
4. Si `SELECT 1` falla por permisos, o el editor no ofrece `AwsDataCatalog`, **para**: anota la operación exacta y el mensaje (`AccessDenied`, etc.). No crees grupos, roles ni políticas.

### Paso 6 — Fija (o verifica) la ubicación de resultados

1. Si al abrir el editor Athena te pide una ubicación de resultados (consulta nueva), intenta fijar:

   ```text
   s3://<BUCKET>/<PREFIX>/athena-results/
   ```

   **Settings / Query configuration → Manage settings** (nombres estándar de la consola Athena).
2. Si el workgroup `primary` **impone** otra ubicación (por *Override client-side settings*) y no te deja elegir la tuya, **para** y consulta al profesor: no sobrescribas la salida de un grupo compartido ni ejecutes la práctica hasta resolverlo.
3. En Learner Lab, la ubicación impuesta por el entorno es la válida si el profesor la ha autorizado para tu prefijo; anota la ubicación **efectiva** en el manifiesto.

### Paso 7 — Sube exactamente tres ficheros (CloudShell)

Desde la carpeta de tu relevo, un fichero por carpeta, sin añadir nada más:

```bash
aws s3 cp ventas.csv   s3://<BUCKET>/<PREFIX>/input/ventas/ventas.csv
aws s3 cp reservas.jsonl s3://<BUCKET>/<PREFIX>/input/reservas/reservas.jsonl
aws s3 cp zonas.csv    s3://<BUCKET>/<PREFIX>/input/zonas/zonas.csv
```

Equivalente en consola: **Amazon S3 → bucket → `<PREFIX>`/input/ventas/** (y así con las otras dos), **Cargar → Agregar archivos**, seleccionando un único fichero en cada carpeta.

Verifica tamaños y que no hay ficheros extra:

```bash
aws s3 ls --recursive s3://<BUCKET>/<PREFIX>/input/
```

Deben aparecer exactamente estos tres objetos:

| Objeto | Carpeta |
|---|---|
| `ventas.csv` | `<PREFIX>/input/ventas/` |
| `reservas.jsonl` | `<PREFIX>/input/reservas/` |
| `zonas.csv` | `<PREFIX>/input/zonas/` |

### Paso 8 — Crea tu base en Glue Data Catalog (Athena)

En el editor Athena, con `AwsDataCatalog` seleccionado, ejecuta **una sentencia por vez**:

```sql
CREATE DATABASE <DB>;
```

donde `<DB>` es tu `piloto_sbd_<unique>` real (paso 2). Si la base ya existe, **para**: elige otro sufijo único, no reutilices la ajena.

### Paso 9 — Crea las tres tablas externas (DDL exacto)

Sustituye `<BUCKET>`, `<PREFIX>` y `<DB>` por tus valores y ejecuta cada sentencia por separado, con tu base seleccionada:

```sql
CREATE EXTERNAL TABLE <DB>.ventas (
  venta_id string, fecha string, comercio_id string, comercio string,
  zona_id string, unidades string, importe string
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
STORED AS TEXTFILE
LOCATION 's3://<BUCKET>/<PREFIX>/input/ventas/'
TBLPROPERTIES ('skip.header.line.count'='1');
```

```sql
CREATE EXTERNAL TABLE <DB>.zonas (
  zona_id string, zona string, tipo_zona string
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
STORED AS TEXTFILE
LOCATION 's3://<BUCKET>/<PREFIX>/input/zonas/'
TBLPROPERTIES ('skip.header.line.count'='1');
```

```sql
CREATE EXTERNAL TABLE <DB>.reservas (
  reserva_id string, fecha string, alojamiento string, zona_id string,
  personas int, ocupacion_pct double, canal string
)
ROW FORMAT SERDE 'org.apache.hive.hcatalog.data.JsonSerDe'
STORED AS TEXTFILE
LOCATION 's3://<BUCKET>/<PREFIX>/input/reservas/';
```

Observaciones:

- Data Catalog guarda **metadatos** sobre los ficheros de S3; Athena lee esos ficheros al consultar. No hace falta crawler ni job de Glue ETL para esta tarea.
- Los CSV se registran como texto (conversión controlada en las vistas) y se salta la cabecera con `skip.header.line.count`. El JSONL debe contener un objeto por línea; `JsonSerDe` lo interpreta tal cual.
- Si una sentencia falla con `AccessDenied`, **para** (sección 6) y anota el error exacto: no amplíes permisos ni cambies de catálogo.

### Paso 10 — Controles previos (detén la tarea si fallan)

Ejecuta cada consulta por separado. La primera debe devolver **cero filas**; si devuelve alguna, detén la práctica y revisa el catálogo de zonas antes de seguir.

Clave única y no vacía en `zonas`:

```sql
SELECT zona_id, count(*) AS n FROM <DB>.zonas
GROUP BY zona_id HAVING zona_id IS NULL OR trim(zona_id) = '' OR count(*) <> 1;
```

Recuentos por fuente:

```sql
SELECT 'ventas' AS fuente, count(*) AS filas FROM <DB>.ventas
UNION ALL SELECT 'reservas', count(*) FROM <DB>.reservas
UNION ALL SELECT 'zonas', count(*) FROM <DB>.zonas;
```

Reservas cuya zona no está en el catálogo:

```sql
SELECT zona_id, count(*) AS reservas_sin_zona FROM <DB>.reservas r
WHERE NOT EXISTS (SELECT 1 FROM <DB>.zonas z WHERE z.zona_id = r.zona_id)
GROUP BY zona_id;
```

Anota los tres resultados. La tercera consulta **no** es un error por sí sola: documenta las zonas desconocidas (en la referencia seed-42: 8 reservas). Lo que no debe ocurrir: claves de `zonas` duplicadas o vacías, ni recuentos muy distintos de los de tu relevo local.

### Paso 11 — Crea las vistas de integración (preagregación + `LEFT JOIN`)

Reglas comunes (mismas que en la Parte 1): ventana `[2026-03-01, 2026-04-15)`; ventas válidas con `venta_id` no vacío y único, fecha en ventana, `zona_id` conocida, `unidades` entre 0 y 500 e `importe` positivo (decimal exacto, `try_cast` controlado); reservas válidas con `reserva_id` no vacío y único, fecha en ventana, `zona_id` conocida y `personas > 0`. Se rechazan **todas** las filas de un ID duplicado. Cada fuente se agrega **por separado** a grano `(dia, zona_id)` antes de unir, para evitar el fanout.

```sql
CREATE VIEW <DB>.ventas_dia AS
WITH contadas AS (
  SELECT *, count(*) OVER (PARTITION BY venta_id) AS n_id,
    try_cast(fecha AS date) AS dia, try_cast(unidades AS integer) AS uds,
    try_cast(importe AS decimal(18,2)) AS total
  FROM <DB>.ventas
)
SELECT dia, zona_id, count(*) AS n_ventas, sum(uds) AS unidades, sum(total) AS importe
FROM contadas v
WHERE venta_id IS NOT NULL AND trim(venta_id) <> '' AND n_id = 1
  AND dia >= DATE '2026-03-01' AND dia < DATE '2026-04-15'
  AND uds BETWEEN 0 AND 500 AND total > DECIMAL '0.00'
  AND EXISTS (SELECT 1 FROM <DB>.zonas z WHERE z.zona_id = v.zona_id)
GROUP BY dia, zona_id;
```

```sql
CREATE VIEW <DB>.reservas_dia AS
WITH contadas AS (
  SELECT *, count(*) OVER (PARTITION BY reserva_id) AS n_id,
    try_cast(fecha AS date) AS dia
  FROM <DB>.reservas
)
SELECT dia, zona_id, count(*) AS n_reservas, sum(personas) AS personas
FROM contadas r
WHERE reserva_id IS NOT NULL AND trim(reserva_id) <> '' AND n_id = 1
  AND dia >= DATE '2026-03-01' AND dia < DATE '2026-04-15'
  AND personas > 0
  AND EXISTS (SELECT 1 FROM <DB>.zonas z WHERE z.zona_id = r.zona_id)
GROUP BY dia, zona_id;
```

```sql
CREATE VIEW <DB>.integrado AS
SELECT v.dia, v.zona_id, z.zona, v.n_ventas, v.unidades, v.importe,
       r.n_reservas, r.personas
FROM <DB>.ventas_dia v
JOIN <DB>.zonas z ON v.zona_id = z.zona_id
LEFT JOIN <DB>.reservas_dia r ON v.dia = r.dia AND v.zona_id = r.zona_id;
```

Interpretación: `integrado` parte de las ventas válidas agregadas. Un contexto de reservas en `NULL` significa «sin reservas válidas ese día/zona», **no** una venta inválida; por eso la unión con reservas es siempre `LEFT JOIN`.

### Paso 12 — Reconciliación y resultados esperados

Ejecuta, en orden:

```sql
SELECT dia, zona_id, count(*) AS n FROM <DB>.integrado
GROUP BY dia, zona_id HAVING count(*) <> 1;
```

```sql
SELECT 'antes' AS paso, count(*) AS grupos, sum(n_ventas) AS ventas,
       sum(unidades) AS unidades, sum(importe) AS importe FROM <DB>.ventas_dia
UNION ALL
SELECT 'despues', count(*), sum(n_ventas), sum(unidades), sum(importe)
FROM <DB>.integrado;
```

```sql
SELECT * FROM <DB>.integrado ORDER BY dia, zona_id;
```

Resultados de control:

- La primera consulta debe devolver **cero filas**: no hay dos filas con la misma clave `(dia, zona_id)` (sin fanout).
- La segunda: `antes` y `despues` con **idénticos** grupos, ventas, unidades e importe.
- La tercera: el detalle para cotejar fecha, zona y medidas con tu agregado local de la Parte 1, clave a clave, no solo por totales.

| Métrica | Referencia seed-42 (solo con esos hashes) | Tu resultado (recomputa desde tus hashes) |
|---|---:|---:|
| Ventas originales | 223 | |
| Ventas válidas | 219 | |
| Grupos `(fecha, zona)` | 194 | |
| Importe válido (antes = después) | 86030.01 | |
| Reservas originales | 361 | |
| Reservas válidas | 353 | |
| Reservas con zona desconocida | 8 | |

Si tus hashes son los de la referencia seed-42, tus cifras deben coincidir. Si no coinciden, no «fuerces» los números: revisa hashes, ventana, reglas de validez y que la cabecera se salta en los CSV. Compara el detalle por clave con el lote local de la Parte 1 y explica cualquier diferencia en tu manifiesto (una diferencia sin explicación invalida la reconciliación).

### Paso 13 — Guarda la evidencia (antes de limpiar)

Conserva **fuera de AWS** (en tu carpeta de entrega local):

- [ ] Manifiesto de ejecución: `<BUCKET>`, `<PREFIX>`/`<RUN>`, `<DB>`, región `us-east-1`, workgroup `primary`, motor 3, catálogo `AwsDataCatalog`, fecha y ubicación efectiva de resultados.
- [ ] SHA-256 de los tres ficheros subidos y comandos de subida ejecutados.
- [ ] SQL ejecutado (DDL, controles, vistas, reconciliación) tal cual, con tus marcadores ya sustituidos.
- [ ] Por cada consulta relevante: **ID de consulta**, estado, **bytes escaneados** y recuentos/totales obtenidos (exportación CSV de la salida o captura de la consola Athena; en la referencia validada, la consulta de contraste escaneó 80 925 bytes).
- [ ] Salida de `integrado` ordenada por clave, para cotejarla con tu agregado local.
- [ ] Incidencias y decisión de continuar/parar. Sin credenciales en ninguna evidencia.

## 5. Qué se entrega y rúbrica

### Lista de entrega

- [ ] Manifiesto con hashes, rutas S3, `<DB>`, región, workgroup, motor y ubicación de resultados.
- [ ] Comandos de subida y verificación `aws s3 ls --recursive` de tu `input/` (exactamente tres ficheros).
- [ ] DDL de base y tres tablas externas, controles previos ejecutados y sus salidas.
- [ ] SQL de las tres vistas y consulta de reconciliación con su salida.
- [ ] Tabla de resultados esperados vs. obtenidos (recomputada desde tus hashes) y comparación por clave con la Parte 1.
- [ ] Evidencia de limpieza: `DROP` ejecutados y verificación de tu prefijo vacío (sección 5.1).

### Rúbrica (suma 10)

| Bloque | Criterio observable | Puntos |
|---|---|---:|
| Preparación y comprobación de permisos | Manifiesto inicial completo (región/workgroup/motor/prefijo/base); `SELECT 1` y comprobación de catálogo registradas; ante un posible `AccessDenied`, error anotado sin ampliar permisos | 1 |
| Subida a S3 y catálogo Glue | Exactamente tres ficheros en tu `input/` con hashes propios; DDL ejecutado sin errores; recuentos por tabla coherentes con el relevo | 2 |
| SQL de integración | Las tres vistas creadas con preagregación independiente y `LEFT JOIN`; detalle `integrado` ordenado por `(dia, zona_id)` entregado | 3 |
| Reconciliación y calidad | Controles previos sin filas en unicidad de `zonas`; totales antes/después idénticos; zonas desconocidas cuantificadas e interpretadas; diferencias explicadas | 2 |
| Trazabilidad y limpieza | IDs de consulta y bytes escaneados conservados; `DROP` en orden y borrado solo del prefijo propio, verificado vacío; bucket intacto | 2 |
| **Total** | | **10** |

Cada bloque se valora por evidencia observable: una consulta «ejecutada» sin ID, salida ni recuento no puntúa. Un permiso denegado registrado correctamente puntúa en preparación; inventar o forzar resultados, no.

### 5.1 Limpieza obligatoria (al terminar, en este orden)

1. **Primero los metadatos del catálogo**, en el editor Athena, una sentencia por vez:

   ```sql
   DROP VIEW IF EXISTS <DB>.integrado;
   DROP VIEW IF EXISTS <DB>.reservas_dia;
   DROP VIEW IF EXISTS <DB>.ventas_dia;
   DROP TABLE IF EXISTS <DB>.reservas;
   DROP TABLE IF EXISTS <DB>.ventas;
   DROP TABLE IF EXISTS <DB>.zonas;
   DROP DATABASE IF EXISTS <DB>;
   ```

   Los `DROP` eliminan metadatos, **no** los objetos de S3.

2. **Después, solo tu prefijo** (CloudShell). Ojo: ejecutar los `DROP` en Athena escribe ficheros de resultados en tu `athena-results/`, así que el borrado de S3 se repite y se verifica:

   ```bash
   aws s3 rm --recursive s3://<BUCKET>/<PREFIX>/
   aws s3 ls --recursive s3://<BUCKET>/<PREFIX>/
   ```

   La segunda orden debe devolver la ruta vacía. Si aún quedan objetos de resultados de Athena dentro de tu prefijo, repite el `rm --recursive` sobre tu prefijo y vuelve a verificar hasta que quede vacío.

3. **Verifica que el resto sigue intacto:** comprueba que el bucket existe y que no has tocado prefijos ajenos (solo debes haber borrado rutas bajo tu `<PREFIX>`). No borres el bucket compartido ni recursos ajenos.

4. Anota en el manifiesto la verificación final: `DROP` ejecutados, listado de tu prefijo vacío y cualquier error encontrado. Conserva fuera de AWS el manifiesto, el SQL y las salidas guardadas en el paso 13.

## 6. Problemas frecuentes

| Síntoma | Causa probable | Acción y regla de parada |
|---|---|---|
| `AccessDenied` al consultar, crear tablas o subir ficheros | El rol del laboratorio no tiene ese permiso sobre tu prefijo, el catálogo o el workgroup | **Para.** Anota operación exacta y mensaje, y avisa al profesor. No edites IAM, no hagas público el bucket, no cambies de workgroup compartido, no amplíes políticas |
| Error de ubicación de resultados: «no output location» / no escribe resultados | No hay ubicación S3 efectiva para las consultas, o el workgroup la bloquea | Revisa *Settings / Query configuration* y la ubicación efectiva de `primary` (paso 6). Si el grupo impone otra ubicación sobre la que no tienes control, **para** y consulta al profesor |
| Recuentos distintos de los esperados | Hashes distintos, ficheros regenerados, cabecera no saltada, ventana o reglas mal aplicadas | Recalcula `sha256sum`, compara tamaños con tu relevo y revisa DDL (`skip.header.line.count`), ventana `[2026-03-01, 2026-04-15)` y `try_cast`. Recomputa tu referencia desde tus hashes; no copies los números seed-42 |
| Totales correctos pero grupos duplicados en `integrado` (sospecha de fanout) | Se unieron fuentes sin preagregar, o `zonas` tiene claves repetidas | Ejecuta el control de unicidad de `zonas` (paso 10). Si falla, **para**: corrige la fuente/catálogo y repite. No entregues un `integrado` con claves duplicadas como válido |
| Claves duplicadas o vacías en `zonas` (el control previo devuelve filas) | Catálogo de zonas corrupto o fichero equivocado | **Detén la práctica.** Verifica el fichero y sus hashes; no continúes con las vistas hasta que el control devuelva cero filas |
| `CREATE DATABASE`/`CREATE TABLE` ya existe | Nombre reutilizado por ti o por otra persona | Elige un sufijo `<unique>` nuevo para tu base (y tu prefijo si hace falta). Nunca reutilices ni borres la base ajena |
| Reservas en `NULL` en `integrado` | Sin reservas válidas ese día/zona (no un error) | Esperado con `LEFT JOIN`: documéntalo como contexto ausente, no como venta inválida |

## 7. Qué NO se ha hecho en esta tarea

- **No hay Glue ETL ni crawler.** Glue Data Catalog se usa aquí solo como catálogo de metadatos (`AwsDataCatalog`); no se ha creado ningún job ETL, ni crawler, ni habilitado inventario automático. `iam:PassRole` (sección 2.1) no interviene en este recorrido.
- **No hay CDC ni streaming.** No se aplican cambios incrementales ni se procesan eventos: eso corresponde a la **Parte 2** de la [Parte 1 / práctica de integración](../005/00-Integracion_y_calidad/UD2_Practica_Integracion_Parte1_dlt.md) (captura y aplicación de cambios), que continúa tras el relevo aquí reutilizado.
- **No se ha trabajado en local en esta tarea.** El relevo (ficheros, hashes y agregado) viene calculado de la Parte 1; aquí se reproduce y reconcilia ese cálculo sobre S3 + Athena, comparando por clave con el lote local.

Siguiente paso: vuelve a la [Parte 1](../005/00-Integracion_y_calidad/UD2_Practica_Integracion_Parte1_dlt.md) para cerrar el informe CRISP-DM con lo aprendido aquí si tu plan de aula lo enlaza, o sigue con la Parte 2 (CDC) según indique el profesor. El itinerario docente validado y su evidencia se conservan en el repositorio para revisión del profesor: [integración paso a paso](../../../99-profesor/pilotos-aws-integracion/02-integracion.md), [workgroup y permisos](../../../99-profesor/pilotos-aws-integracion/00-athena-workgroup-permisos.md) y [evidencia de la ejecución validada](../../../99-profesor/pilotos-aws-integracion/evidencia-sbd-94a3065e8f1d.md).

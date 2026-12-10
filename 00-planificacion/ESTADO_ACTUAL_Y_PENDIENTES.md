# Estado actual y pendientes — SBD 2026/2027

Este documento es la **fuente única de seguimiento** para saber qué está terminado, qué queda abierto y qué notas antiguas deben leerse como históricas.

Para la vista corta (qué está dado, qué toca ya, qué queda lejos) está `HORIZONTE.md` en la raíz del módulo.

## Seguimiento inmediato — 09/12/2026

- **Publicado y verificado en Moodle:** Titanic SBD UD02 `511271` y PIA UD03 `511270`, visibles, entrega 02/12 de 15:30 a 17:30 peninsular, sobre 10, hoja sin conexión, rúbricas y plantilla `entrega.md`; PIA incluye el cuaderno 15. El cuestionario 05 es independiente y no se publicó en esta operación.
- **Avance 03/12:** primera práctica de HDFS completada; la segunda (HDFS + Spark en EMR) quedó parcial y se continúa en la próxima sesión. Incidencia de acceso: el puerto 22 del grupo de seguridad del primario no siempre está abierto; SSM no disponible. DuckDB → Parquet sigue aplazado.
- **RustFS 1.0.7:** candidato local en lugar de MinIO, no requisito. En manwe se validó Docker y API S3 (bucket, PUT/GET Titanic, SHA-256 coincidente y 403 anónimo); salud de consola OK. Interfaz y puesto de aula sin probar; no desplegado.
- **Ampliaciones de S3 en Moodle:** carpeta `517815`, oculta al alumnado, con la ampliación Python/Boto3, la guía S3/RustFS/MinIO y el laboratorio de caída de nodos. Sin entrega ni calificación; materiales mantenidos fuera del repositorio público. Antes de abrirlos al alumnado, comprobar el entorno de aula y decidir el formato.
- **[Práctica de caída de nodos RustFS](../ud02-almacenamiento-ingesta/03-practicas/arranque-ud2/UD2_Practica_RustFS_Alta_Disponibilidad.md), independiente de Titanic:** cuatro contenedores en un equipo, un volumen por nodo y un cliente Boto3 que mide lectura con SHA-256 y escritura por separado. En el ensayo del documento, las dos operaciones funcionaron con cero y un nodo detenido; con dos detenidos se conservó la lectura y la escritura devolvió `503`. Tras reiniciar los nodos, la escritura se recuperó al reintentar. Hubo `503` adicionales en otro ensayo, por lo que la práctica pide observar también tras 30 segundos. No prueba la redundancia del punto de entrada ni la caída de un equipo físico. Preparada y ensayada en el portátil, no impartida ni publicada.
- **Avance confirmado:** Titanic fase 1 funcionó en AWS el 02/12; no consta el estado de las entregas individuales.
- **Miércoles 09/12, impartido (confirmación docente):** teoría NoSQL (MongoDB y Cassandra) y [actividad de incidencias del centro](../ud02-almacenamiento-ingesta/03-practicas/arranque-ud2/UD2_Actividad_NoSQL_Incidencias.md) por parejas. Entregas no comprobadas. [Cuestionario NoSQL](../ud02-almacenamiento-ingesta/04-evaluacion/quiz-nosql-mongodb-cassandra.gift) de 10 preguntas preparado, sobre 10, con hoja del alumnado; **no importado en Moodle** y no consta su realización. La carpeta Moodle `449264` contiene material MongoDB anterior, **no** la teoría `004-NoSQL_MongoDB-Cassandra.md`. Ficha en GitHub (`c298e8f`); guion privado `02-GUION_NOSQL_INCIDENCIAS.md`.
- **Cuestionarios UD02:** en Moodle figuran «Bloques y Réplicas HDFS» y «HDFS en clúster Spark»; no duplicarlos. `quiz-ud2.gift` no aparece como actividad; banco no revisado. Para el cierre, valorar añadir una pregunta aplicada de NoSQL al GIFT general.
- **Jueves 10/12 (2 h):** 40 min de simulación local de HDFS (`01A-GUION_HDFS.md`, desde el minuto 10) y 80 min para retomar la segunda práctica, Spark + HDFS en EMR (`TareaHDFS.md`), sin repetir la primera práctica real. Orden reversible si AWS está listo al inicio. Comprobar antes el acceso SSH al primario.
- **Miércoles 16/12 (1 h):** rematar lo que quede pendiente del jueves. DuckDB → Parquet se aplaza a otra sesión.
- **Material HDFS:** `TareaHDFS.md` contiene la práctica de ficheros (impartida el 03/12) y la segunda práctica por alumno con EMR + Spark, parcialmente impartida. Hay guion docente y GIFT local de bloques/réplicas. No se ha cotejado ese GIFT ni la rúbrica con las actividades que ya existen en Moodle.

## Lectura rápida

| Bloque | Estado actual | Qué hacer |
| ------ | ------------- | -------- |
| Reorganización gruesa y fina | ✅ Cerrada | No reabrir salvo incidencias concretas. |
| Sitio público MkDocs | ✅ Cerrado en forma | Mantenerlo sin material interno, docente o archivado; regenerar en destino si se copia con Unison. |
| UD1 — revisión didáctica | ✅ Revisada | Usarla como referencia para el resto de unidades. |
| UD2–UD6 — revisión didáctica | ✅ Cerrada | UD2, UD3, UD4, UD5 y UD6 revisadas. |
| Alineación curricular RA/CE | ✅ Criterio cerrado | Aplicarlo al revisar cada unidad; no mover materiales sin revisión de unidad. |
| Evaluación criterial y Moodle | ✅ Configurada | Séneca por RA/CE; calificador Moodle, matriz y plantilla preparados. |
| Inicio de curso SBD | ✅ Material preparado | Presentación breve, diagnóstico inicial y guiones de las dos primeras sesiones. |
| Arquitecturas Big Data / Medallion | ✅ Cerrado | Mantener como núcleo lakehouse/Medallion + streaming-first; no abrir más arquitecturas salvo necesidad concreta. |
| Infraestructura docente | ✅ Preparada en documentación | Validar acceso real a Airbyte/Postgres y AWS Academy antes de clase. |
| UD1 — mapa y sesión de matemática aplicada | ✅ Material preparado y validado | Notebook guiado de 60 min y mapa complementario creados; pendientes de decidir fecha de uso y publicar junto con los materiales UD1 cuando corresponda. |

## Criterio de verdad actual

En un momento anterior la reforma se dio por concluida. Después, al revisar con más detalle, se detectaron materiales incompletos, huecos didácticos y tareas nuevas. Por tanto:

- Las menciones antiguas a “reforma completa” son **históricas**.
- Este documento manda sobre listas antiguas de pendientes.
- Los documentos de informe siguen siendo útiles como evidencia de lo hecho, pero no como estado vivo.

## Bloques de seguimiento

### 1. Alineación curricular RA/CE

**Estado:** criterio docente cerrado.

La separación entre **Sistemas de Big Data** y **Big Data Aplicado** queda definida por enfoque evaluativo:

- **SBD**: sistema, arquitectura, integración, almacenamiento, procesamiento, calidad, seguridad, cuadros de mando técnicos y elección de herramientas.
- **Big Data Aplicado**: solución aplicada, cliente, negocio, explotación, monitorización de servicios, estabilidad, BI final y toma de decisiones.

No se deben mover materiales físicamente todavía. La decisión debe aplicarse al revisar cada unidad, separando qué queda como ruta principal SBD, qué queda como ampliación, qué se archiva y qué se deja preparado para BDA.

Decisiones principales:

- Power BI completo y MLOps/cloud avanzado quedan como material para BDA o archivo en SBD.
- Spark/PySpark, Spark Structured Streaming, almacenamiento, ingesta, calidad, RGPD y Medallion quedan como núcleo SBD.
- Metabase/Superset, Airflow, AWS Academy y proyecto integrador son compartidos, pero con enfoque evaluativo distinto.
- Grafana/Kibana/Prometheus deben tratarse como BDA o ampliación compartida salvo que se reduzcan a visualización técnica mínima.

Fuentes:

- `00-planificacion/matriz_alineacion_curricular_sbd_bigdata_aplicado.md`
- `00-planificacion/herramientas_usadas_curso.md`

### 1.1 Evaluación criterial y Moodle

**Estado:** configuración documental cerrada; pendiente solo de montar y probar
el curso plantilla cuando Moodle esté disponible.

- Séneca calcula la nota oficial por RA: RA1 30 %, RA2 20 %, RA3 25 % y RA4
  25 %, con CE uniformes dentro de cada RA.
- Moodle organiza evidencias por UD con categorías de media ponderada y total
  informativo; no sustituye la calificación criterial.
- La cobertura y acreditación individual se registra por CE, incluidas defensas
  de actividades cooperativas y recuperaciones equivalentes.

Fuentes:

- `00-planificacion/CONFIGURACION_CALIFICADOR_MOODLE_2026_2027.md`
- `00-planificacion/MATRIZ_SEGUIMIENTO_RA_CE_2026_2027.md`
- `00-planificacion/plantilla_seguimiento_ra_ce.csv`

### 2. Revisión didáctica de UD2–UD6

**Estado:** cerrada.

UD1 se revisó en profundidad y UD2–UD6 ya tienen revisión didáctica cerrada. La revisión incluyó ruta pública, navegación, foco evaluativo SBD/BDA, prácticas principales, ampliaciones y actualización de estado.

Acciones por unidad:

| Unidad | Revisión pendiente |
| ------ | ------------------ |
| UD2 — Almacenamiento e ingesta | ✅ Revisada: se reforzó la ruta didáctica, mini-ingesta, calidad operativa, RGPD, métricas y costes. |
| UD3 — Procesamiento distribuido | ✅ Revisada: se reforzó la ruta Spark, Parquet, particionado, benchmark y streaming; Kibana/Grafana quedan como ampliación. |
| UD4 — BI y orquestación | ✅ Revisada: se reforzó ruta BI técnica/orquestación, modelo estrella, ejemplos correcto/incorrecto de dashboard y flujo pipeline → dashboard. |
| UD5 — Spark MLlib | ✅ Revisada: se reforzó criterio antes del código, features, métricas, baseline, errores comunes y conexión con notebooks/ejemplos. |
| UD6 — Proyecto integrador | ✅ Revisada: se reforzó ruta por fases, separación SBD/BDA/PIA, plantillas por fase y entregables mínimos aceptables. |

Fuente:

- `00-planificacion/PENDIENTES_REVISION_CONTENIDOS.md`

### 3. Arquitecturas Big Data / Medallion

**Estado:** cerrado.

Ya se amplió la teoría de arquitectura y se creó una actividad Medallion. También se creó una práctica local UD2 con flujo:

```text
raw CSV/JSON → Bronze Parquet → Silver limpio → Gold consultable → DuckDB/Spark
```

Decisiones cerradas:

- La actividad de diseño Medallion de UD1 queda fijada en **parejas**. No se convierte en mini-proyecto porque su función es preparar criterio arquitectónico antes de la práctica técnica.
- La práctica local Medallion de UD2 queda formalizada como evaluable mediante `ud02-almacenamiento-ingesta/04-evaluacion/UD2_Practica_Medallion_Entrega_y_Rubrica.md`.
- La conexión SBD/BDA queda delimitada: SBD evalúa arquitectura, ingesta, capas, formato, calidad, procesamiento y consulta técnica; BDA puede reutilizar Gold para BI de negocio y toma de decisiones.
- La revisión posterior de arquitecturas confirma como núcleo **lakehouse/Medallion** y **event-driven/streaming-first**. `Data products/Data Mesh` se incluye como modelo organizativo; `Data Fabric`, `HTAP` y microservicios quedan como mención contextual, no como práctica central.

Fuentes:

- `00-planificacion/nota_pendiente_mejora_arquitecturas.md`
- `00-planificacion/INFORME_REFORMA_ARQUITECTURAS.md`
- `00-planificacion/INFORME_HUECO_HADOOP_SPARK.md`
- `00-planificacion/INFORME_PRACTICA_LOCAL_MEDALLION.md`

### 4. Infraestructura docente no bloqueante

**Estado:** documentación preparada; validación técnica pendiente antes de usarla en clase.

Las prácticas principales funcionan con herramientas locales. Las ampliaciones de infraestructura quedan preparadas así:

- Airbyte se asume ya instalado en servidor Proxmox.
- El destino Airbyte queda fijado como **Postgres**, no DuckDB.
- AWS Academy queda preparada para S3 + Glue Crawler + Athena, con plan B si los permisos del laboratorio no permiten completar la práctica.
- Antes de impartirla hay que validar acceso real desde el aula, credenciales, conectores, Postgres y permisos AWS Academy.

Fuente:

- `00-planificacion/ESTADO_REFORMA_SBD_2026_2027.md`
- `ud02-almacenamiento-ingesta/05-recursos/practica-herramientas-reales/README.md`
- `ud02-almacenamiento-ingesta/90-archivo/airbyte-antiguo/practica-airbyte-gui-proxmox-original.md` (histórico)
- `ud02-almacenamiento-ingesta/05-recursos/practica-herramientas-reales/aws-ingesta-serverless.md`

### 5. Sitio público MkDocs

**Estado:** cerrado en forma; requiere regeneración si se copia entre equipos.

El sitio público se genera con MkDocs y no debe tratarse como fuente canónica:

- `site/` está ignorado en Git; no se versiona la salida generada.
- La publicación se construye desde Markdown con `mkdocs build --strict`.
- Al copiar el repositorio con **Unison**, los enlaces simbólicos pueden no copiarse correctamente. En el equipo de destino hay que regenerar el sitio siguiendo el checklist de abajo en lugar de confiar en una copia previa de `site/`.
- Si se usa otro ordenador, comprobar primero que el entorno de MkDocs está instalado y después ejecutar el build estricto antes de publicar.

**Checklist de regeneración en destino:**

```bash
# 1. Crear symlinks de unidades (nav_generator.py los necesita)
cd docs
ln -sf ../ud01-introduccion-big-data    ud01-introduccion-big-data
ln -sf ../ud02-almacenamiento-ingesta   ud02-almacenamiento-ingesta
ln -sf ../ud03-procesamiento-distribuido ud03-procesamiento-distribuido
ln -sf ../ud04-bi-orquestacion          ud04-bi-orquestacion
ln -sf ../ud05-spark-mllib              ud05-spark-mllib
ln -sf ../ud06-proyecto                 ud06-proyecto
cd ..

# 2. Crear symlinks de plantillas
ln -sf 00-planificacion/plantillas     plantillas
ln -sf ../00-planificacion/plantillas  docs/plantillas

# 3. Asegurar que mkdocs + tema material están instalados
#    (si no: pip install mkdocs mkdocs-material)

# 4. Build estricto
mkdocs build --strict
```

Validación conocida:

- `mkdocs build --strict` pasa correctamente.
- Los mensajes de anclas antiguas en UD1 aparecen como `INFO`, no como errores bloqueantes.

## Continuación sin memoria externa

Si se retoma este repositorio desde otro ordenador o sin memoria de sesión, leer primero este documento y después revisar los últimos commits locales.

Últimos bloques cerrados:

| Commit | Bloque cerrado | Qué quedó hecho |
| ------ | -------------- | --------------- |
| `c4e311b` | Medallion evaluable | Se formalizó la entrega/rúbrica de la práctica Medallion de UD2 y se cerró la conexión curricular SBD/BDA. |
| `c5fe9b5` | Arquitecturas Big Data | Se ampliaron las arquitecturas relevantes: lakehouse/Medallion y event-driven/streaming-first como núcleo; Data Mesh como contexto organizativo; Data Fabric/HTAP/microservicios como menciones. |
| `b5ac37b` | Airbyte + AWS Academy | Se prepararon las prácticas optativas de herramientas reales: Airbyte sobre Proxmox con destino Postgres y AWS Academy con S3, Glue Crawler y Athena, incluyendo plan B y limpieza. |
| `bf1c600` | Estado portable | Se actualizó este documento para poder continuar desde otro equipo sin depender de memoria externa. |
| `dacf6a5`–`61af324` | Sincronización y limpieza | Exclusión de material profesor/privado en `.gitignore`, commits temáticos de UD1 a UD6, limpieza de borradores/notebooks ajenos en UD5 y subida completa a GitHub. |

Estado operativo actual:

- La ruta principal del curso queda cubierta con herramientas locales: Python, dlt, DuckDB, Parquet y Spark/PySpark.
- Airflow es la única herramienta de orquestación evaluable de UD4. Mage AI se retiró de la ruta activa y se trasladó a `90-archivo/mage-ai/`: no debe recuperarse salvo revisión docente expresa. Si en el futuro se necesitara una alternativa, se evaluarán Prefect, Dagster o Kestra desde una necesidad didáctica concreta.
- Airbyte y AWS Academy son ampliaciones realistas, no bloqueantes ni imprescindibles para evaluar UD2.
- No hay que depender de Engram para saber qué se hizo: este fichero es la fuente viva de continuidad.
- Antes de impartir las ampliaciones hay que validar infraestructura real: URL/credenciales Airbyte, conectividad a Postgres, conectores disponibles, permisos AWS Academy, región y salida Athena.

## Correcciones verificadas

- Mage AI se archivó y dejó de ser una alternativa activa o evaluable frente a Airflow.
- La tabla RA/CE de UD03 ya marca Grafana y Kibana como ampliación.
- `mkdocs build --strict` genera correctamente la página y navegación de `ud06-proyecto/guion_proyecto.md`.

## Elementos que NO son pendientes vivos

Estos elementos pueden aparecer con palabras como “pendiente”, “revisar” o casillas `[ ]`, pero no deben tratarse automáticamente como tareas abiertas del curso:

- `00-planificacion/prompt_*`: instrucciones históricas de trabajo.
- `00-planificacion/plantillas/*`: plantillas para alumnado/profesorado; sus casillas vacías son parte del uso normal.
- Informes de cierre anteriores: documentan decisiones ya tomadas, aunque incluyan secciones de pendientes ya absorbidas aquí.
- Material en `90-archivo/`: archivo histórico salvo que este documento diga expresamente que hay que recuperarlo.

## Organización de ejercicios por unidad

- UD1 reúne todos sus ejercicios en `ud01-introduccion-big-data/03-practicas/`:
  cada actividad conserva juntos enunciado, rúbrica, entrega y materiales de partida.
  Los cuestionarios están en `03-practicas/cuestionarios/`; se retiró la separación
  en `04-evaluacion/` de esta unidad.
- El índice es `ud01-introduccion-big-data/03-practicas/README.md`; el listado de
  publicación Moodle está en `99-profesor/moodle/02-actividades/PLAN_PUBLICACION_UD1.md`
  dentro de UD1.
- Al llegar a las demás unidades, aplicar este mismo criterio si una actividad
  está repartida entre prácticas y evaluación. No reorganizarlas anticipadamente.

## Orden recomendado de trabajo

1. **Validación técnica de infraestructura**: hacer solo antes de impartir las ampliaciones Airbyte/AWS. No bloquea la ruta principal del curso.
2. **Mantenimiento normal**: cualquier cambio nuevo debe actualizar este documento y quedar en un commit de unidad de trabajo.

## Regla de mantenimiento

Cuando aparezca un pendiente nuevo:

1. Añadirlo aquí.
2. Si procede, enlazar el informe o documento donde se detectó.
3. No crear nuevas listas paralelas de pendientes salvo que sean checklists internas de una tarea concreta.

## Pendientes finales

1. [ ] **Prefect / Big Data Aplicado:** consultar con su profesorado la propuesta de piloto en `00-planificacion/PROPUESTA_PREFECT_BIG_DATA_APLICADO.md`. No modifica Airflow ni la evaluación de SBD.
2. [ ] **Infraestructura de ampliaciones:** antes de impartir Airbyte o AWS Academy, validar desde el aula la URL y credenciales de Airbyte, conectividad y conectores de Postgres, y permisos, región y salida Athena de AWS Academy.
3. [ ] **Cambio de equipo con Unison:** regenerar el sitio en destino con `mkdocs build --strict` después de reconstruir los enlaces simbólicos indicados en este documento.
4. [x] **UD1 — guion de tercera y cuarta sesiones:** preparado en `ud01-introduccion-big-data/99-profesor/GUION_TERCERA_CLASE_SBD_2026_2027.md`, con el documento puente `UD1_P0_00_Por_que_estadistica.md` como arranque antes de estadística aplicada, cápsula matemática y EDA. Tercera sesión: miércoles, 60 minutos, diseño técnico y enganche estadístico. Cuarta sesión: jueves, 120 minutos, estadística y matemática aplicada. Horario semanal confirmado: 1 hora los miércoles y 2 horas los jueves. PDF Moodle generado y build estricto validado. Mantener la segunda sesión centrada en el caso de comercio y «Big Data en una página».
5. [x] **UD1 — continuidad tras modelado:** el 18-11-2026 el alumnado trabajó principalmente en terminar los laboratorios P2 y P3. No se confirma la finalización individual ni la impartición completa del guion de EDA preparado.
6. [x] **UD1 — arquitecturas y Medallion:** ya se vieron en clase, según confirmación del profesor; no planificarlos de nuevo como contenido pendiente.
7. [x] **UD1 — introducción a ingesta:** el profesor confirma que el 19-11-2026 se utilizaron en clase la ficha `03-practicas/ingesta-datos/UD1_Ingesta_Practica_Aula.md` y `ingesta_clase.zip`, y da por terminado el bloque. El detalle de ejecución por pareja y el canal de publicación no están confirmados. Se comenzará UD2 después de consolidar los cambios entre equipos.
8. [ ] **UD2 — consolidación tras comparación entre equipos:** preservados sin modificar tres originales de Airbyte en `ud02-almacenamiento-ingesta/90-archivo/airbyte-antiguo/`; añadidas una guía y una práctica dlt independientes, probadas con Conda en `sbd-lab` en el equipo docente y pendientes de probar en aula. Python y CLI DuckDB son de la misma versión y leen la misma base de prueba. No sincronizar en bloque. Recuperados la ficha y el ZIP de ingesta de UD1, usados en clase, y la corrección de las notas. Quedan por revisar la comparativa, la documentación docente del estudio, AWS, las tareas evaluables y los cambios de Kafka/Redpanda en UD3 antes de incorporarlos. No cambiar las entregas ya publicadas.

## Agenda para la próxima sesión

- [ ] Revisar los guiones y materiales existentes de las primeras sesiones, la presentación del módulo y el estado real de SBD; no duplicar lo que ya esté preparado o impartido.
- [ ] A partir de esa revisión, preparar o ajustar el guion de la clase de dos horas con el enfoque de PIA: presentación breve, continuación efectiva de UD1, objetivos y ruta alternativa según el tiempo disponible.
- [ ] Revisar qué materiales de UD0/inicio y UD1 se publicarán en Moodle; organizar los archivos temporales por unidad y separar documentación PDF, ejemplos y prácticas. Mantener `Moodle/` excluida de Git y los Markdown/notebooks fuente como materiales maestros.

# Rúbrica y evaluación — Práctica de HDFS y Spark en Amazon EMR (UD2)

> **SBD · UD2 · AWS Academy Learner Lab**
>
> Práctica por alumno: creación de un clúster EMR con Spark, operaciones con ficheros en HDFS, inspección de bloques y lectura del Parquet con Spark. **Máximo: 10 puntos.**
>
> La nota combina **tres instrumentos**: rúbrica de práctica, cuestionario objetivo y observación en aula. No se evalúa todo con un único tipo de prueba.

## Instrumentos y peso

| Instrumento | Qué evalúa | Peso |
|---|---|---:|
| **Rúbrica de práctica** | Clúster, ciclo de vida HDFS, bloques/réplicas, lectura con Spark y cierre seguro | **7** |
| **Cuestionario objetivo** (GIFT, 10 preguntas) | Conceptos de HDFS y decisiones operativas de EMR | **2** |
| **Observación en aula** | Predicción, distinción local/HDFS, honestidad y limpieza | **1** |

## A. Rúbrica de práctica — 7 puntos

| # | Criterio | Puntos | Conseguido | En proceso | Insuficiente |
|---|---|---:|---|---|---|
| 1 | **Clúster EMR correcto y seguro** | 1,5 | Crea el clúster con **Spark**, `m4.large`, 1 primario y 1–2 core, `vockey`, `EMR_DefaultRole`/`EMR_EC2_DefaultRole` y región `us-east-1`. No deja recursos de más. | Algún parámetro incorrecto que no impide trabajar (por ejemplo, un task innecesario) o falta justificar una elección. | No selecciona Spark, usa un tipo no permitido o deja recursos encendidos. |
| 2 | **Ciclo de vida de ficheros en HDFS** | 2 | Crea el directorio, carga el Parquet, lista y comprueba tamaño, copia, mueve y recupera. Distingue disco local de HDFS y verifica la integridad del archivo recuperado. | Completa la mayoría de operaciones, pero alguna falta o no comprueba la integridad. | No carga el archivo o confunde sistemáticamente local y HDFS. |
| 3 | **Bloques, réplicas y ubicaciones** | 1,5 | Ejecuta `hdfs fsck ... -files -blocks -locations` y explica bloques, tamaño y réplicas observadas. Relaciona el bloque único del Parquet de 2,1 MiB con los cuatro bloques del simulador. | Lee la salida, pero no interpreta algún dato o no la compara con el modelo de papel. | No usa `fsck` o afirma resultados que no aparecen en la salida. |
| 4 | **Lectura del Parquet con Spark** | 1,5 | Ejecuta un script con `spark-submit` que lee `hdfs:///...`, muestra el esquema, cuenta filas y muestra algunas filas. Explica que `count()` y `show()` son acciones que lanzan trabajos. | El script funciona parcialmente o no explica la diferencia entre esquema y acción. | No ejecuta Spark o el script no lee HDFS. |
| 5 | **Cierre, evidencias y seguridad** | 0,5 | Termina el clúster, comprueba que no quedan instancias ni EBS y entrega evidencias sin claves ni datos de la cuenta. | Cierra con ayuda o la evidencia es incompleta pero no expone secretos. | Deja el clúster o recursos activos, o incluye credenciales. |

**Niveles:** conseguido = puntos completos; en proceso = mitad de los puntos; insuficiente = 0. Se admiten medios puntos.

## B. Cuestionario objetivo — 2 puntos

- **Instrumento:** `quiz-hdfs-bloques-replicas.gift`, 10 preguntas de corrección automática.
- **Momento:** al cerrar la práctica, individual.
- **Nota:** `aciertos / 10 × 2`, redondeada a una décima.
- **Contenido:** bloques, NameNode/DataNodes, factor de replicación, pérdida de nodos, `fsck`, `scp` frente a `put`, espacio bruto de las réplicas, selección de Spark y datos efímeros.
- No se proyectan las claves antes ni durante la prueba.

## C. Observación en aula — 1 punto

Lista de comprobación del profesor durante la sesión:

| Indicador | Sí | No |
|---|---|---|
| Predice el resultado antes de ejecutar cada comando | | |
| Distingue disco local de HDFS al explicar `scp` y `-put` | | |
| Interpreta la salida de `fsck` sin inventar datos | | |
| Cierra y limpia sin que haya que recordárselo | | |

**Puntuación:** 4 indicadores = 1 punto; 2–3 = 0,5; 0–1 = 0.

## Nota final

`Nota = rúbrica (0–7) + cuestionario (0–2) + observación (0–1)`, sobre 10.

Si el laboratorio bloquea la creación del clúster por permisos, cuota o crédito, **no se penaliza** la parte de infraestructura: se valora la demostración docente y la explicación del alumnado. El cuestionario y la observación siguen puntuando.

## Evidencias mínimas

1. Clúster en estado **Waiting** con la aplicación Spark y los tipos de instancia.
2. `hdfs dfs -ls -h` tras la carga.
3. `hdfs fsck ... -files -blocks -locations` con la interpretación.
4. Salida de `spark-submit` con esquema, recuento y filas.
5. Confirmación de **Terminated** y cierre del laboratorio.

Sin capturas también es válido si el texto identifica comandos, salidas y resultados reales. No inventar salidas: si algo falló, se describe la incidencia.

## Registro en Moodle

Para no duplicar la nota en el total del curso, se recomienda **una única tarea** con máximo 10 y la nota final introducida a mano, usando el cuestionario y la observación como evidencias. Si se prefiere desglose, el cuestionario va como actividad separada de máximo 2 y queda excluido del total informativo para no sumar dos veces.

## Entrega

Un único documento o conjunto de capturas con las evidencias. No se suben claves, archivos `.pem`, credenciales, tokens ni capturas de **AWS Details**.

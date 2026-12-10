# Cuestionario: bloques y réplicas en HDFS

> Cuestionario evaluable de la práctica de HDFS y Spark en EMR: 10 preguntas, **2 puntos de 10**. Se realiza al cerrar la práctica.

1. Un archivo de **400 MiB** se almacena en HDFS con bloques de **128 MiB**. ¿Cómo queda dividido?

2. ¿Qué afirmación distingue correctamente las funciones del **NameNode** y de los **DataNodes** en HDFS?

3. En HDFS, ¿qué significa un **factor de replicación de 3**?

4. ¿Cuándo queda un archivo irrecuperable en el modelo didáctico de réplicas estudiado?

5. En el simulador, las réplicas están distribuidas así:
   - **B1:** N1, N2 y N3.
   - **B2:** N2, N3 y N4.
   - **B3:** N3, N4 y N1.
   - **B4:** N4, N1 y N2.

   Si fallan **N1, N2 y N3** a la vez, ¿qué réplicas quedan vivas en cada bloque y el archivo completo sigue siendo reconstruible?

6. ¿Qué información permite consultar la siguiente orden y modifica los datos o la distribución de las réplicas?

   ```bash
   hdfs fsck /user/hadoop/archivo -files -blocks -locations
   ```

7. Al crear el clúster EMR para leer el Parquet con Spark, ¿qué aplicación hay que seleccionar al crearlo y por qué?

8. Al terminar la sesión de Learner Lab, ¿qué ocurre con los datos guardados solo en el HDFS del clúster EMR?

9. ¿Qué diferencia hay entre `scp` al nodo primario y `hdfs dfs -put`?

10. Un archivo de 400 MiB se guarda con factor de replicación 3. ¿Cuánto espacio bruto ocupan todas sus réplicas?

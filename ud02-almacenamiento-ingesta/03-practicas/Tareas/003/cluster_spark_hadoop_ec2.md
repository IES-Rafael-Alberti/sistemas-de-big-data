# Alternativa manual: clúster Spark y HDFS con tres instancias EC2

> **Ampliación opcional para una sesión futura.** Esta guía no sustituye la práctica actual con Amazon EMR ni propone crear ahora infraestructura en AWS. Explica cómo montar manualmente un laboratorio efímero con **Amazon Linux 2023**, **Amazon Corretto 11**, **Hadoop 3.3.6** y **Spark 3.5.7**. No es una configuración de producción: no incluye alta disponibilidad, Kerberos ni cifrado.

## 1. Arquitectura y decisiones

Se utilizan tres instancias EC2 y nombres privados definidos en `/etc/hosts`:

| Nombre | Función HDFS | Función Spark |
|---|---|---|
| `master` | NameNode | Master |
| `worker1` | DataNode | Worker |
| `worker2` | DataNode | Worker |

El usuario del sistema es `ec2-user`. Toda la comunicación del clúster emplea **IP o nombres privados**. En particular:

- HDFS se anuncia como `hdfs://master:9000`, nunca como `localhost`.
- Spark se anuncia como `spark://master:7077`.
- Los datos se almacenan únicamente en `worker1` y `worker2`, con `dfs.replication=2`.
- Spark usa Standalone; no se instala ni se inicia YARN.

Antes de empezar, hay que sustituir todos los valores entre `<...>` por los datos reales del laboratorio. No se deben copiar esos marcadores literalmente.

## 2. Comprobaciones previas: coste y capacidad

Antes de lanzar nada:

1. Revisa el presupuesto y las alertas disponibles en la cuenta o en AWS Academy Learner Lab.
2. Consulta el precio por hora de las instancias y de los volúmenes EBS en la región elegida. Tres instancias encendidas y sus discos generan coste aunque no ejecuten trabajos.
3. Comprueba las cuotas y los tipos de instancia permitidos por la cuenta. Como punto de partida docente, valora `t3.medium` (4 GiB) o un equivalente disponible; una `t2.micro` no es adecuada para acumular demonios Java. Si solo se permite una instancia de 2 GiB, reduce recursos y ejecuta únicamente los ejemplos mínimos.
4. Selecciona tres volúmenes raíz `gp3` de unos 20 GiB, con borrado al terminar la instancia, y comprueba que el tamaño es suficiente para las descargas y los datos de prueba.
5. Anota qué recursos vas a crear para poder comprobar después que no queda ninguno activo.

## 3. Crear la red de acceso del laboratorio

Crea las tres instancias desde la consola de EC2, en la misma VPC y subred, con estas características:

- AMI **Amazon Linux 2023**.
- Nombres de instancia `master`, `worker1` y `worker2`.
- El par de claves autorizado por el laboratorio.
- IP pública solo si es necesaria para el acceso SSH docente; los demonios del clúster siempre usan direcciones privadas.

Utiliza un **grupo de seguridad exclusivo para el clúster** con estas reglas de entrada:

| Origen | Protocolo y puerto | Finalidad |
|---|---|---|
| IP pública de confianza del profesor, con sufijo `/32` | TCP 22 | SSH |
| El propio grupo de seguridad | TCP, todos los puertos | Comunicación interna entre los tres nodos, incluidos puertos dinámicos de Spark |

La autorreferencia al grupo permite HDFS y Spark solo entre las instancias asociadas. **No abras 7077, 8080, 9000, 9870 ni ningún otro puerto a `0.0.0.0/0` o `::/0`.** Mantén la salida necesaria para descargar los paquetes oficiales.

Anota las IP privadas y crea esta tabla antes de continuar:

| Nombre | IP privada |
|---|---|
| `master` | `<IP_PRIVADA_MASTER>` |
| `worker1` | `<IP_PRIVADA_WORKER1>` |
| `worker2` | `<IP_PRIVADA_WORKER2>` |

## 4. Conexión SSH y credenciales de AWS

Conéctate desde el equipo del profesor a cada nodo con el par de claves de EC2:

```bash
chmod 400 <RUTA_CLAVE.pem>
ssh -i <RUTA_CLAVE.pem> ec2-user@<IP_PUBLICA_DEL_NODO>
```

Amazon Linux 2023 ya incluye AWS CLI v2:

```bash
aws --version
```

**Que la CLI esté instalada no concede permisos de AWS.** Las operaciones necesitan credenciales y autorización IAM. Si alguna ampliación necesita llamar a AWS desde una instancia, se asocia un **perfil de instancia** con una política de mínimo privilegio. No se ejecuta `aws configure` con claves estáticas, no se copian claves a las instancias y no se guardan credenciales en esta guía, en scripts ni en Git. Este montaje de HDFS y Spark no necesita credenciales de AWS dentro de los nodos.

## 5. Preparar los tres nodos

Ejecuta esta sección **en `master`, `worker1` y `worker2`**.

### 5.1. Java y resolución de nombres

Amazon Linux 2023 usa `dnf` como gestor de paquetes:

```bash
sudo dnf update -y
sudo dnf install -y java-11-amazon-corretto-devel
java -version
javac -version
```

La ruta de Corretto 11 incluye la arquitectura del sistema (por ejemplo, `/usr/lib/jvm/java-11-amazon-corretto.x86_64`). Compruébala y deriva `JAVA_HOME` del ejecutable instalado, en lugar de suponer una ruta idéntica en todas las AMI:

```bash
readlink -f "$(command -v javac)"
export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
printf '%s\n' "$JAVA_HOME"
```

Añade los nombres privados del clúster en los tres nodos, sustituyendo las IP:

```bash
sudo tee -a /etc/hosts > /dev/null <<'EOF'
<IP_PRIVADA_MASTER> master
<IP_PRIVADA_WORKER1> worker1
<IP_PRIVADA_WORKER2> worker2
EOF

getent hosts master worker1 worker2
```

Desde cada nodo, los tres nombres deben resolver a las IP privadas correctas.

### 5.2. Descargar y verificar Hadoop 3.3.6

Descarga el archivo y su suma SHA-512 del archivo oficial de Apache:

```bash
cd /tmp
curl -fLO https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz
curl -fLO https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz.sha512
sed -E 's/^SHA512 \([^)]*\) = ([0-9a-f]+)$/\1  hadoop-3.3.6.tar.gz/' \
  hadoop-3.3.6.tar.gz.sha512 | sha512sum -c -
```

La salida debe terminar en `hadoop-3.3.6.tar.gz: OK`. El `sed` normaliza el nombre interno que aparece en el `.sha512` publicado sin cambiar el resumen criptográfico. Si la comprobación falla, no instales el archivo.

Instala Hadoop en la misma ruta en los tres nodos:

```bash
sudo tar -xzf hadoop-3.3.6.tar.gz -C /opt
sudo ln -sfn /opt/hadoop-3.3.6 /opt/hadoop
sudo chown -R ec2-user:ec2-user /opt/hadoop-3.3.6
sudo mkdir -p /opt/hadoop-data/namenode /opt/hadoop-data/datanode
sudo chown -R ec2-user:ec2-user /opt/hadoop-data
```

### 5.3. Descargar y verificar Spark 3.5.7

Sigue en los tres nodos:

```bash
cd /tmp
curl -fLO https://archive.apache.org/dist/spark/spark-3.5.7/spark-3.5.7-bin-hadoop3.tgz
curl -fLO https://archive.apache.org/dist/spark/spark-3.5.7/spark-3.5.7-bin-hadoop3.tgz.sha512
sha512sum -c spark-3.5.7-bin-hadoop3.tgz.sha512

sudo tar -xzf spark-3.5.7-bin-hadoop3.tgz -C /opt
sudo ln -sfn /opt/spark-3.5.7-bin-hadoop3 /opt/spark
sudo chown -R ec2-user:ec2-user /opt/spark-3.5.7-bin-hadoop3
```

La comprobación debe mostrar `spark-3.5.7-bin-hadoop3.tgz: OK`.

### 5.4. Variables de entorno

Añade al final de `/home/ec2-user/.bashrc` en los tres nodos:

```bash
cat >> ~/.bashrc <<'EOF'

export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
export HADOOP_HOME=/opt/hadoop
export HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
export SPARK_HOME=/opt/spark
export PATH="$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$SPARK_HOME/bin:$SPARK_HOME/sbin:$PATH"
EOF

source ~/.bashrc
hadoop version
spark-submit --version
```

## 6. Configurar HDFS distribuido

Esta configuración se copia **igual en los tres nodos**. Las rutas de NameNode y DataNode pueden aparecer en el mismo archivo: cada demonio utiliza la que le corresponde.

### 6.1. Entorno de los demonios

Añade a `/opt/hadoop/etc/hadoop/hadoop-env.sh`:

```bash
cat >> /opt/hadoop/etc/hadoop/hadoop-env.sh <<'EOF'

export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
export HADOOP_HEAPSIZE_MAX=512
EOF
```

### 6.2. `core-site.xml`: endpoint real del NameNode

Crea `/opt/hadoop/etc/hadoop/core-site.xml`:

```bash
cat > /opt/hadoop/etc/hadoop/core-site.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <property>
    <name>fs.defaultFS</name>
    <value>hdfs://master:9000</value>
  </property>
</configuration>
EOF
```

Este valor debe ser idéntico en los tres nodos. `localhost` sería incorrecto: en un worker señalaría al propio worker y no al NameNode de `master`.

### 6.3. `hdfs-site.xml`: directorios y dos réplicas

Crea `/opt/hadoop/etc/hadoop/hdfs-site.xml`:

```bash
cat > /opt/hadoop/etc/hadoop/hdfs-site.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <property>
    <name>dfs.namenode.name.dir</name>
    <value>file:///opt/hadoop-data/namenode</value>
  </property>
  <property>
    <name>dfs.datanode.data.dir</name>
    <value>file:///opt/hadoop-data/datanode</value>
  </property>
  <property>
    <name>dfs.replication</name>
    <value>2</value>
  </property>
</configuration>
EOF
```

### 6.4. Lista de DataNodes

Crea `/opt/hadoop/etc/hadoop/workers` en los tres nodos:

```bash
cat > /opt/hadoop/etc/hadoop/workers <<'EOF'
worker1
worker2
EOF
```

`master` no aparece porque en esta práctica no ejecuta un DataNode.

## 7. Formatear e iniciar HDFS

> El formateo se realiza **una sola vez, únicamente en `master` y solo con un clúster nuevo**. Repetirlo sobre un NameNode con datos destruye su espacio de nombres. No formatees los workers.

En `master`:

```bash
hdfs namenode -format
hdfs --daemon start namenode
jps
```

En **`worker1` y `worker2`**, por separado:

```bash
hdfs --daemon start datanode
jps
```

Al iniciar cada demonio de forma explícita no hace falta copiar la clave privada del profesor al master ni configurar SSH sin contraseña entre nodos.

Comprueba desde `master`:

```bash
hdfs dfsadmin -report
```

El informe debe mostrar `Live datanodes (2)`. Si no aparecen ambos, revisa `/etc/hosts`, el grupo de seguridad y los registros de `/opt/hadoop/logs` antes de continuar.

Crea y comprueba un archivo:

```bash
hdfs dfs -mkdir -p /user/ec2-user/prueba
printf 'hadoop\nspark\nhdfs distribuido\n' > /tmp/prueba.txt
hdfs dfs -put /tmp/prueba.txt /user/ec2-user/prueba/prueba.txt
hdfs dfs -ls /user/ec2-user/prueba
hdfs fsck /user/ec2-user/prueba/prueba.txt -files -blocks -locations
```

El resultado de `fsck` debe mostrar el bloque con **dos réplicas**, ubicadas en los dos DataNodes.

## 8. Configurar e iniciar Spark Standalone

En los tres nodos crea `/opt/spark/conf/spark-env.sh`:

```bash
cat > /opt/spark/conf/spark-env.sh <<'EOF'
export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
export HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
export SPARK_MASTER_HOST=master
export SPARK_MASTER_PORT=7077
export SPARK_WORKER_CORES=1
export SPARK_WORKER_MEMORY=1g
export SPARK_DAEMON_MEMORY=512m
EOF
```

Crea también `/opt/spark/conf/spark-defaults.conf` en los tres nodos:

```bash
cat > /opt/spark/conf/spark-defaults.conf <<'EOF'
spark.master                  spark://master:7077
spark.hadoop.fs.defaultFS     hdfs://master:9000
spark.executor.memory         512m
spark.executor.cores          1
EOF
```

Inicia el Master únicamente en `master`:

```bash
start-master.sh
jps
```

Inicia un Worker en **cada uno** de `worker1` y `worker2`:

```bash
start-worker.sh spark://master:7077
jps
```

Spark 3.5.7 registra cada Worker con `start-worker.sh`. Si un Worker no se registra, consulta los archivos de `/opt/spark/logs` y comprueba que `master` resuelve a su IP privada.

## 9. Verificar Spark y la lectura de HDFS

Desde `master`, ejecuta el ejemplo distribuido:

```bash
spark-submit \
  --master spark://master:7077 \
  --class org.apache.spark.examples.SparkPi \
  /opt/spark/examples/jars/spark-examples_2.12-3.5.7.jar 10
```

Después abre una sesión de Spark Shell, también en `master`:

```bash
spark-shell --master spark://master:7077
```

Dentro de la shell:

```scala
val archivo = sc.textFile("hdfs://master:9000/user/ec2-user/prueba/prueba.txt")
archivo.count()
archivo.collect().foreach(println)
:quit
```

El recuento debe ser `3`. Así se comprueban conjuntamente el registro en Spark Standalone y el acceso al NameNode remoto, no a un HDFS local ficticio.

## 10. Consultar las interfaces sin exponerlas a Internet

Las interfaces web no necesitan reglas públicas. Desde el equipo del profesor, abre un túnel SSH hacia `master`:

```bash
ssh -i <RUTA_CLAVE.pem> -N \
  -L 9870:localhost:9870 \
  -L 8080:localhost:8080 \
  ec2-user@<IP_PUBLICA_MASTER>
```

Mientras el túnel permanezca abierto:

- NameNode: <http://localhost:9870>.
- Spark Master: <http://localhost:8080>.

En la interfaz de Spark deben aparecer dos Workers vivos. La interfaz del NameNode permite comprobar también los dos DataNodes. Estas URL con `localhost` son **locales al equipo que crea el túnel**, no endpoints de la configuración del clúster.

## 11. Parada y borrado completo

Primero detén los servicios. En `worker1` y `worker2`:

```bash
stop-worker.sh
hdfs --daemon stop datanode
```

En `master`:

```bash
stop-master.sh
hdfs --daemon stop namenode
```

Después, desde la consola de AWS:

1. Termina **las tres instancias EC2**, no solo `master`.
2. Espera a que las tres aparezcan como `terminated`.
3. Comprueba que se han borrado sus tres volúmenes raíz EBS. Elimina cualquier volumen huérfano creado para esta práctica.
4. Revisa que no queden instantáneas, IP elásticas ni otros recursos asociados al laboratorio.
5. Contrasta la lista final con la anotación inicial de recursos y revisa el presupuesto.

Detener una instancia no equivale a terminarla: el volumen EBS puede seguir generando coste.

## 12. Fuentes oficiales

- Amazon Linux 2023, [AWS CLI v2 incluida](https://docs.aws.amazon.com/linux/al2023/ug/awscli2.html).
- Amazon Linux 2023, [gestión de paquetes con DNF](https://docs.aws.amazon.com/linux/al2023/ug/package-management.html).
- Amazon Linux 2023, [Java y disponibilidad de Amazon Corretto 11](https://docs.aws.amazon.com/linux/al2023/ug/java.html).
- Apache Spark 3.5.7, [Spark Standalone Mode](https://spark.apache.org/docs/3.5.7/spark-standalone.html).
- Apache Hadoop 3.3.6, [Hadoop Cluster Setup](https://hadoop.apache.org/docs/r3.3.6/hadoop-project-dist/hadoop-common/ClusterSetup.html).
- Apache Archive: [Hadoop 3.3.6](https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz) y [suma SHA-512](https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz.sha512).
- Apache Archive: [Spark 3.5.7 para Hadoop 3](https://archive.apache.org/dist/spark/spark-3.5.7/spark-3.5.7-bin-hadoop3.tgz) y [suma SHA-512](https://archive.apache.org/dist/spark/spark-3.5.7/spark-3.5.7-bin-hadoop3.tgz.sha512).

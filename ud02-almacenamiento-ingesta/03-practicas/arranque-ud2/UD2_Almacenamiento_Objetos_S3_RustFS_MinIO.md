# Almacenamiento de objetos: Amazon S3, RustFS y MinIO

Esta guía es **opcional** y no forma parte de la tarea de Titanic de hoy. La opción principal sigue siendo **Amazon S3 en AWS Academy Learner Lab**. Usa RustFS en local solo si lo autoriza el profesor; MinIO se presenta como referencia histórica de laboratorio.

| Servicio | Dónde guarda los objetos | Cómo se conecta Boto3 |
|---|---|---|
| Amazon S3 | En AWS, dentro de tu cuenta de laboratorio | Región y credenciales temporales de AWS |
| RustFS | En un volumen de Docker de tu equipo | API `127.0.0.1:9000` y credenciales locales |
| MinIO CE | En otro volumen de Docker de tu equipo | API `127.0.0.1:9100` y credenciales locales |

## 1. Recordatorio: S3 en Learner Lab

Un **bucket** es el contenedor de objetos; cada objeto tiene una **clave** (*key*), como `datos/ejemplo.txt`, que lo identifica dentro del bucket. Mantén el bucket privado y bloquea el acceso público. S3 es un servicio de AWS: **no hay que instalar Docker para usarlo**.

Sigue la [práctica de S3 por consola](UD2_Practica_S3_Learner_Lab.md) para iniciar Learner Lab, crear el bucket y subir y recuperar un objeto. Para Python, consulta la [ampliación de Boto3](UD2_Ampliacion_S3_desde_Python.md).

Si vas a usar Boto3, inicia el laboratorio y copia sus credenciales **temporales** en las tres variables de entorno `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` y `AWS_SESSION_TOKEN`, siguiendo la ampliación. No las incluyas en código, capturas, entregas, repositorios ni mensajes; tampoco ejecutes comandos que muestren su valor. Cuando caduquen, obtén las tres de nuevo. Elige la región real del bucket.

Con Boto3 instalado y las variables cargadas, este ejemplo lee un objeto ya existente en AWS; sustituye los valores por los tuyos. No lleva `endpoint_url`:

```python
import boto3

s3 = boto3.client("s3", region_name="us-east-1")  # Región del bucket
objeto = s3.get_object(Bucket="mi-bucket-existente", Key="datos/ejemplo.txt")
print(objeto["Body"].read().decode("utf-8"))
```

Al terminar, cierra el laboratorio según sus instrucciones. En la terminal puedes retirar las credenciales temporales con `unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN`.

## 2. Alternativa local autorizada: RustFS

RustFS es un servidor de almacenamiento de objetos escrito en Rust. Ofrece una API compatible con operaciones de S3, pero **no es AWS** ni garantiza todas sus funciones. Aquí se ejecuta en un solo contenedor: sirve para practicar, no para montar un servicio de producción. Necesitas Docker en marcha y Boto3 instalado en tu entorno Python (`python -m pip install boto3`). El ejemplo usa credenciales públicas de muestra, desechables y **solo para este laboratorio**, distintas de las de AWS. Otros usuarios con acceso al servicio de Docker pueden inspeccionar las variables del contenedor.

```bash
export LOCAL_ACCESS_KEY='sbdlaboratorio'
export LOCAL_SECRET_KEY='sbdlaboratorio-clave-solo-local'
docker run -d --name sbd-rustfs \
  -p 127.0.0.1:9000:9000 -p 127.0.0.1:9001:9001 \
  -e RUSTFS_ACCESS_KEY="$LOCAL_ACCESS_KEY" \
  -e RUSTFS_SECRET_KEY="$LOCAL_SECRET_KEY" \
  -e RUSTFS_ADDRESS=:9000 -e RUSTFS_CONSOLE_ADDRESS=:9001 \
  -e RUSTFS_CONSOLE_ENABLE=true \
  -v sbd-rustfs-data:/data \
  rustfs/rustfs:1.0.7 /data
```

La API está en `http://127.0.0.1:9000` y la consola en <http://127.0.0.1:9001>. Inicia sesión con los valores locales anteriores. Los puertos se publican solo en el equipo local; HTTP y estas credenciales no son adecuados para producción.

## 3. MinIO CE: referencia histórica opcional

MinIO Community Edition también es un servidor que puedes alojar para almacenar objetos y acceder a ellos con la API de S3. Aparece en muchos tutoriales: sigue siendo útil para entender el patrón, pero su repositorio está archivado y sus binarios históricos no reciben actualizaciones. No se ofrece una imagen oficial anónima actual para esta edición. Solo para un laboratorio aislado, usa esta imagen **antigua y de terceros** de Bitnami Legacy, que no recibe actualizaciones. RustFS es la alternativa local recomendada.

Usa las mismas variables locales de muestra del apartado anterior, nunca las de AWS:

```bash
docker run -d --name sbd-minio \
  -p 127.0.0.1:9100:9000 -p 127.0.0.1:9101:9001 \
  -e MINIO_ROOT_USER="$LOCAL_ACCESS_KEY" \
  -e MINIO_ROOT_PASSWORD="$LOCAL_SECRET_KEY" \
  -e MINIO_BROWSER=on -e MINIO_CONSOLE_PORT_NUMBER=9001 \
  -v sbd-minio-data:/bitnami/minio/data \
  docker.io/bitnamilegacy/minio:2025.7.23-debian-12-r5
```

La API está en `http://127.0.0.1:9100` y la consola en <http://127.0.0.1:9101>. Bitnami conserva las credenciales de la primera inicialización en el volumen: cambiarlas en el comando no necesariamente las cambia en un volumen existente.

## 4. Prueba local común con Boto3

Con uno de los servidores en marcha y las variables `LOCAL_ACCESS_KEY` y `LOCAL_SECRET_KEY` definidas en la misma terminal, guarda este código como `prueba_local.py`. Por defecto usa RustFS; para MinIO, cambia únicamente el puerto del endpoint de `9000` a `9100`.

```python
import hashlib
import os
import uuid

import boto3
from botocore.config import Config

access_key = os.environ["LOCAL_ACCESS_KEY"]
secret_key = os.environ["LOCAL_SECRET_KEY"]
if not access_key or not secret_key:
    raise ValueError("Se necesitan credenciales locales no vacías")

s3 = boto3.client(
    "s3",
    endpoint_url="http://127.0.0.1:9000",
    region_name="us-east-1",
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
)
bucket = f"sbd-prueba-{uuid.uuid4().hex}"
key = "ejemplo/saludo.txt"
contenido = "Prueba local de almacenamiento de objetos.\n".encode("utf-8")

s3.create_bucket(Bucket=bucket)
s3.put_object(Bucket=bucket, Key=key, Body=contenido)
recuperado = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
original_sha = hashlib.sha256(contenido).hexdigest()
recuperado_sha = hashlib.sha256(recuperado).hexdigest()
if original_sha != recuperado_sha:
    raise ValueError("Los SHA-256 no coinciden")
print(f"Bucket: {bucket}; SHA-256 verificado: {recuperado_sha}")
```

Ejecuta `python prueba_local.py`. Cada ejecución crea un bucket nuevo con texto sintético y comprueba la integridad; no modifica el CSV de Titanic. Se pasan explícitamente las credenciales locales: si faltan, el programa falla en vez de recurrir a credenciales AWS.

## 5. Incidencias y cierre

- **Puerto ocupado o nombre de contenedor existente:** revisa `docker ps -a` y los puertos antes de volver a arrancar. Si `9000` está ocupado, cambia el puerto del equipo (por ejemplo, `-p 127.0.0.1:19000:9000`) y usa `19000` también en `endpoint_url`. No elimines contenedores ajenos.
- **No conecta:** comprueba que Docker está activo y consulta `docker logs sbd-rustfs` o `docker logs sbd-minio`. Espera a que termine el arranque y usa el puerto de API, no el de consola.
- **Acceso denegado:** comprueba las credenciales del servicio correspondiente, la región y, en AWS, que las tres credenciales del laboratorio no hayan caducado. En MinIO, recuerda que el volumen conserva las credenciales iniciales.
- **Parar no borra datos:** usa `docker stop sbd-rustfs` o `docker stop sbd-minio`; `docker start` seguido del nombre lo arranca de nuevo. Los volúmenes nombrados conservan los objetos incluso si se elimina el contenedor. No borres volúmenes salvo que quieras perder sus datos y hayas comprobado su contenido.

## Siguiente práctica: fallos de nodos

En la [práctica de RustFS y alta disponibilidad](UD2_Practica_RustFS_Alta_Disponibilidad.md) montarás un clúster de cuatro nodos y comprobarás si sigue leyendo y escribiendo cuando se detienen uno y dos nodos. Es una ampliación independiente de Titanic.

## Referencias

- [Práctica de S3 por consola](UD2_Practica_S3_Learner_Lab.md) y [ampliación S3 con Python](UD2_Ampliacion_S3_desde_Python.md).
- [AWS: objetos y buckets de S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) y [credenciales temporales](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html).
- [Boto3: configuración](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/configuration.html) y [cliente S3](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html).
- [RustFS: instalación con Docker](https://docs.rustfs.com/en/installation/container/docker) y [versión 1.0.7](https://github.com/rustfs/rustfs/releases/tag/1.0.7).
- [MinIO CE: README del repositorio archivado](https://github.com/minio/minio#readme).
- [Bitnami MinIO: README histórico y variables](https://github.com/bitnami/containers/blob/ebc89a3a8131a328e5bc17c6ad6247211be18c94/bitnami/minio/README.md) y [registro Bitnami Legacy](https://hub.docker.com/r/bitnamilegacy/minio).

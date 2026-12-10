# Práctica: disponibilidad de almacenamiento con RustFS

**Objetivo:** comprobar por separado la lectura y la escritura de objetos cuando fallan nodos de un almacenamiento distribuido. Esta práctica es independiente y utiliza solo recursos locales; no necesita una cuenta ni servicios de AWS.

## Antes de empezar

Necesitas Docker con Compose, Python 3, `venv`, conexión para descargar la imagen y Boto3, y el puerto local 19200 libre. Trabaja en un directorio nuevo. Los cuatro contenedores comparten el mismo ordenador: simulan fallos de nodo, pero no protegen frente al fallo del ordenador, del disco físico o de Docker.

La API del cliente siempre será `http://127.0.0.1:19200`, publicada únicamente por **node1**. No pares node1 durante el experimento: así aislamos el cuórum de almacenamiento de la disponibilidad del punto de entrada. Si node1 falla, el cliente pierde acceso aunque el resto del clúster pudiera funcionar. Un balanceador delante de varios nodos sería necesario para estudiar la alta disponibilidad del frontend; no se configura aquí.

## 1. Crear el clúster

Crea `compose.yaml` con este contenido. Cada servicio tiene su propio volumen nombrado y todos comparten la misma lista de cuatro destinos. Compose crea una red privada con DNS para los nombres de servicio.

```yaml
x-rustfs: &rustfs
  image: rustfs/rustfs:1.0.7
  environment:
    RUSTFS_ACCESS_KEY: laboratorio
    RUSTFS_SECRET_KEY: laboratorio-clave-local
    RUSTFS_RPC_SECRET: laboratorio-rpc-clave-local
    RUSTFS_VOLUMES: "http://node{1...4}:9000/data"
    RUSTFS_ADDRESS: ":9000"
    RUSTFS_CONSOLE_ENABLE: "false"

services:
  node1:
    <<: *rustfs
    ports:
      - "127.0.0.1:19200:9000"
    volumes:
      - data1:/data
  node2:
    <<: *rustfs
    volumes:
      - data2:/data
  node3:
    <<: *rustfs
    volumes:
      - data3:/data
  node4:
    <<: *rustfs
    volumes:
      - data4:/data

volumes:
  data1:
  data2:
  data3:
  data4:
```

Las credenciales son **exclusivas del laboratorio**, están en texto claro y el tráfico usa HTTP. No reutilices estas claves ni expongas el puerto en redes públicas. En producción se necesitan credenciales seguras y TLS. No añadas un `command:` con los destinos: esta imagen ya incorpora `RUSTFS_VOLUMES` al comando de arranque.

```bash
docker compose up -d
docker compose ps
docker compose logs --tail=30
python3 -m venv .venv
. .venv/bin/activate
python -m pip install boto3
```

Espera a que arranquen los cuatro nodos. Si la primera conexión falla, consulta los registros y vuelve a intentarlo; `up -d` no garantiza que el servicio ya esté listo. No continúes hasta crear correctamente el bucket y el objeto de referencia.

## 2. Cliente único y referencia

Crea `prueba.py`. El cliente fija endpoint y credenciales locales, firma SigV4 y direccionamiento por ruta; no utiliza credenciales del entorno ni contacta con AWS. Los tiempos de espera y reintentos son cortos para que un fallo no bloquee la práctica indefinidamente.

```python
import hashlib
import sys
import uuid

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

BUCKET = "practica-disponibilidad"
BASELINE = b"Referencia de integridad del laboratorio RustFS\n"
SHA = hashlib.sha256(BASELINE).hexdigest()
s3 = boto3.client(
    "s3", endpoint_url="http://127.0.0.1:19200",
    aws_access_key_id="laboratorio", aws_secret_access_key="laboratorio-clave-local",
    region_name="us-east-1",
    config=Config(signature_version="s3v4", s3={"addressing_style": "path"},
                  connect_timeout=3, read_timeout=5,
                  retries={"total_max_attempts": 2, "mode": "standard"}),
)


def ejecutar(nombre, accion):
    try:
        resultado = accion()
        print(f"{nombre}: OK {resultado or ''}")
        return True
    except (BotoCoreError, ClientError, ValueError) as error:
        print(f"{nombre}: ERROR {type(error).__name__}: {error}")
        return False


def leer():
    cuerpo = s3.get_object(Bucket=BUCKET, Key="referencia.txt")["Body"].read()
    recibido = hashlib.sha256(cuerpo).hexdigest()
    if recibido != SHA:
        raise ValueError(f"SHA-256 distinto: {recibido}; esperado: {SHA}")
    return f"SHA-256={recibido} (coincide)"


def escribir(fase):
    clave = f"pruebas/{fase}-{uuid.uuid4().hex}.txt"
    s3.put_object(Bucket=BUCKET, Key=clave, Body=f"Fase {fase}\n".encode())
    return f"clave nueva: {clave}"


if len(sys.argv) != 2 or sys.argv[1] not in {"inicio", "cero", "uno", "dos", "recuperado"}:
    sys.exit("Uso: python prueba.py inicio|cero|uno|dos|recuperado")
fase = sys.argv[1]
if fase == "inicio":
    # La escritura condicional impide sobrescribir una referencia existente.
    if not ejecutar("CREAR BUCKET", lambda: s3.create_bucket(Bucket=BUCKET)):
        sys.exit(1)
    if not ejecutar("CREAR REFERENCIA", lambda: s3.put_object(
        Bucket=BUCKET, Key="referencia.txt", Body=BASELINE, IfNoneMatch="*"
    )):
        sys.exit(1)
    print(f"SHA-256 esperado: {SHA}")
else:
    lectura = ejecutar("LECTURA REFERENCIA", leer)
    escritura = ejecutar("ESCRITURA NUEVA", lambda: escribir(fase))
    if not (lectura and escritura):
        sys.exit(1)
```

Ejecuta `python prueba.py inicio` una sola vez. Guarda el SHA-256 mostrado como evidencia: en las fases siguientes se compara con el calculado a partir del contenido original. La lectura y la escritura se intentan independientemente, aunque falle una. Si reutilizas volúmenes con un bucket existente, usa otro directorio de proyecto Compose o consulta al profesorado; no sobrescribas la referencia. Un error en la creación inicial obliga a resolverlo antes de seguir.

## 3. Hipótesis y experimento

Según la documentación de RustFS, un conjunto de cuatro unidades con la clase STANDARD automática utiliza **dos fragmentos de datos y dos de paridad**: el cuórum de lectura es **dos** y el de escritura, **tres**. Nuestra hipótesis es que, con dos nodos parados, podrá leerse la referencia pero fallará la escritura; con uno parado se esperan ambas operaciones. Anota lo que ocurra, incluidos errores y tiempos de espera.

El cuórum de fragmentos no es una garantía de que toda la petición S3 responda. Si obtienes un `503`, registra el código S3 que muestra Boto3 y repite la prueba tras 30 segundos, sin cambiar el número de nodos detenidos. Conserva ambos resultados: así puedes distinguir un fallo transitorio de uno que persiste durante tu observación.

Ejecuta cada fase por separado y guarda la salida completa de `docker compose ps -a` y de Python. El comando de Python puede devolver un código distinto de cero cuando falle una operación: es parte de lo que se mide. Una escritura usa siempre una clave nueva, incluso al repetir una fase. Los fallos de escritura no demuestran que la lectura haya fallado, ni al contrario.

```bash
# 0 nodos parados
python prueba.py cero

# 1 nodo parado
docker compose stop node4
docker compose ps -a
python prueba.py uno

# 2 nodos parados
docker compose stop node3
docker compose ps -a
python prueba.py dos

# Recuperación de ambos nodos, conservando sus volúmenes
docker compose start node3 node4
docker compose ps
docker compose logs --tail=30
python prueba.py recuperado
```

Tras el arranque, espera a que los nodos vuelvan a estar disponibles; si la recuperación aún está en curso, registra el resultado y repite la prueba. `stop` realiza una parada ordenada, no reproduce todos los efectos de un apagón o una partición de red. Opcionalmente, para investigar una terminación brusca en otro ensayo, sustituye la parada de un nodo por `docker compose kill node4` y documenta la diferencia; después vuelve a iniciarlo.

## 4. Observaciones y entrega

| Fase | Nodos parados | Lectura: resultado y SHA-256 | Escritura: resultado y clave/error | Evidencia o tiempo |
|---|---|---|---|---|
| Inicial | 0 |  |  |  |
| Un fallo | 1 |  |  |  |
| Dos fallos | 2 |  |  |  |
| Recuperación | 0 |  |  |  |

Entrega la tabla, el SHA-256 esperado, las salidas y una explicación breve:

1. ¿Coinciden los resultados con la hipótesis? ¿Qué operaciones han tenido éxito o han fallado en cada fase? Si hay una discrepancia, describe qué observaste sin dar por demostrada su causa.
2. ¿Por qué pueden ser diferentes el cuórum de lectura y el de escritura? ¿Qué limita esta prueba al mantener node1 activo?
3. ¿Por qué la redundancia no sustituye a una copia de seguridad independiente? Considera borrados accidentales, corrupción y pérdida del ordenador.

## 5. Finalizar sin borrar datos

`docker compose stop` detiene los servicios; `docker compose down` elimina contenedores y red, pero **conserva los volúmenes nombrados**. Para reanudar, usa `docker compose up -d`. No añadas `-v`: eliminaría los datos de los volúmenes.

## Fuentes oficiales

- [RustFS: instalación distribuida](https://docs.rustfs.com/en/installation/linux/multiple-node-multiple-disk) y [configuración de erasure coding](https://docs.rustfs.com/en/installation/requirement/ec-configuration).
- [RustFS: operaciones del clúster y cuórum](https://docs.rustfs.com/en/operations/cluster-lifecycle).
- [Docker Compose: redes](https://docs.docker.com/compose/how-tos/networking/) y [volúmenes](https://docs.docker.com/engine/storage/volumes/).
- [Boto3: configuración de clientes](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/configuration.html) y [PutObject](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3/client/put_object.html).

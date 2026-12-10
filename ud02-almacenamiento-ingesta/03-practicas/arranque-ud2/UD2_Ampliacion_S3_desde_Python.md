# UD2 · Leer un CSV privado de Amazon S3 desde Python

**Ampliación opcional, después de la demostración del profesor.** Vas a leer el CSV de tu bucket desde Python sin hacerlo público. No forma parte de la rúbrica.

## 1. Antes de empezar

- Necesitas Python 3, una terminal Bash y un Learner Lab activo que permita consultar las credenciales temporales. Si no puedes usar Python o el laboratorio bloquea el acceso, sigue la demostración.
- Si vas a hacer esta ampliación, **todavía no borres el bucket ni cierres el laboratorio**: la harás entre la comprobación de la subida y la limpieza de la práctica principal.
- Anota en S3 el **nombre exacto** del bucket, su **región** (por ejemplo, `us-east-1` si es la tuya) y la **clave** del CSV (por ejemplo, `lecturas_servicio.csv`).
- Mantén activado **Block all public access**. Python accede como cliente autenticado; no tienes que cambiar permisos, abrir el bucket a Internet ni crear claves permanentes.

## 2. Prepara Python en una carpeta de trabajo

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install boto3
```

Guarda esto como `leer_s3.py`, sin añadir ninguna credencial al archivo:

```python
import argparse
from contextlib import closing

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

parser = argparse.ArgumentParser(description="Lee un CSV sintético de S3.")
parser.add_argument("bucket")
parser.add_argument("region")
parser.add_argument("key")
args = parser.parse_args()

try:
    s3 = boto3.client("s3", region_name=args.region)
    response = s3.get_object(Bucket=args.bucket, Key=args.key)
    with closing(response["Body"]) as body:
        csv_text = body.read().decode("utf-8-sig")
except NoCredentialsError:
    raise SystemExit("No se han encontrado credenciales de AWS.")
except ClientError as error:
    code = error.response["Error"]["Code"]
    raise SystemExit(f"S3 no ha devuelto el CSV: {code}.")

print(f"Leído: s3://{args.bucket}/{args.key}")
print("\n".join(csv_text.splitlines()[:3]))
```

## 3. Usa las credenciales temporales del laboratorio

1. En el panel de Learner Lab, abre **AWS Details** y busca **AWS CLI → Show**. No es necesario instalar AWS CLI: solo vas a usar los tres valores que muestra el panel.
2. En la terminal Bash, pega **el bloque completo** de abajo, cambiando el nombre, la región y la clave de ejemplo en la última línea. Cuando aparezca cada aviso, pega **solo el valor** correspondiente y pulsa Intro. La terminal no mostrará los valores.

```bash
(
  read -r -s -p 'aws_access_key_id: ' AWS_ACCESS_KEY_ID || exit 1
  printf '\n'
  read -r -s -p 'aws_secret_access_key: ' AWS_SECRET_ACCESS_KEY || exit 1
  printf '\n'
  read -r -s -p 'aws_session_token: ' AWS_SESSION_TOKEN || exit 1
  printf '\n'
  export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
  python leer_s3.py 'sbd-ud2-g03-k7m4' 'us-east-1' 'lecturas_servicio.csv'
)
```

Las credenciales solo se exportan dentro de ese bloque. No las pegues como comandos, no las guardes en archivos y no compartas el panel **AWS Details** ni capturas que lo muestren.

## 4. Comprueba la lectura y cierra el lab

- Compara la cabecera y las primeras filas impresas con el CSV original. El script solo lo lee; no crea ni modifica objetos en AWS.
- Si sale `ExpiredToken`, vuelve a consultar las credenciales de una sesión activa. Si sale `AccessDenied`, comprueba con el profesor la cuenta, el bucket y la clave. No desactives el bloqueo público ni cambies permisos para solucionarlo.
- Al terminar, sigue la limpieza de la práctica principal: borra tus objetos y tu bucket, comprueba que ya no aparece y pulsa **End Lab**.

[Credenciales en Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html) · [Lectura de un objeto con `get_object`](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3/client/get_object.html)

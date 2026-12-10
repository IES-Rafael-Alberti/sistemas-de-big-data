from contextlib import closing
# tenéis que instalar boto3 para poder ejecutar este script.
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuración
bucket = "dwes-2627-demo"
region = "us-east-1"
key = "titanic.csv"

# Las credenciales se cargan automáticamente desde ~/.aws/credentials
# Boto3 busca credenciales en:
# 1. Variables de entorno: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN
# 2. Archivo de configuración: ~/.aws/credentials
# 3. IAM role (si se ejecuta en AWS)

try:
    # Crear cliente S3 sin pasar credenciales explícitamente
    # boto3 las carga automáticamente desde ~/.aws/credentials
    s3 = boto3.client("s3", region_name=region)
    response = s3.get_object(Bucket=bucket, Key=key)
    with closing(response["Body"]) as body:
        csv_text = body.read().decode("utf-8-sig")
except NoCredentialsError:
    raise SystemExit("No se han encontrado credenciales de AWS.")
except ClientError as error:
    code = error.response["Error"]["Code"]
    raise SystemExit(f"S3 no ha devuelto el CSV: {code}.")

print(f"Leído: s3://{bucket}/{key}")
print("\n".join(csv_text.splitlines()[:3]))
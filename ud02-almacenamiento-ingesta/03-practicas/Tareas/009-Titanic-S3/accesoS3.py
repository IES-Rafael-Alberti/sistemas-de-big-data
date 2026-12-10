from contextlib import closing
# tenéis que instalar boto3 para poder ejecutar este script.
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

#a configurar por el usuario de AWS, 
bucket = "dwes-2627-demo"
region = "us-east-1"  
# Estas credenciales son de ejemplo y no deben ser usadas en producción.
# deberían obtenerese desde las variables de entorno o un archivo de configuración seguro.
# Tenéis que usar las credenciales de vuestro usuario de AWS para poder acceder al bucket.
AWS_ACCESS_KEY_ID = os.environ["AWS_ACCESS_KEY_ID"]  
AWS_SECRET_ACCESS_KEY = os.environ["AWS_SECRET_ACCESS_KEY"]
AWS_SESSION_TOKEN = os.environ["AWS_SESSION_TOKEN"]
key = "latencias_web.csv"

try:
    s3 = boto3.client("s3",
    region_name=region,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
)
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
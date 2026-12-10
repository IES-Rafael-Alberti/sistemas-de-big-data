import io
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuración
bucket = "dwes-2627-demo"
region = "us-east-1"
key = "latencias_web.csv"

try:
    s3 = boto3.client("s3", region_name=region)
    
    # Obtener el objeto S3
    response = s3.get_object(Bucket=bucket, Key=key)
    
    # Envolver el Body en TextIOWrapper para leer línea a línea
    # como si fuera un archivo local
    with io.TextIOWrapper(response["Body"], encoding="utf-8-sig") as f:
        # Opción 1: Leer las primeras 40 líneas
        print("=" * 60)
        print("Primeras 40 líneas del archivo CSV:")
        print("=" * 60)
        
        for i, linea in enumerate(f, 1):
            print(f"{i:3d}: {linea.rstrip()}")  # rstrip() elimina el \n al final
            
            if i >= 40:
                break
    
    print(f"\n✓ Leído desde: s3://{bucket}/{key}")
    
except NoCredentialsError:
    raise SystemExit("❌ No se han encontrado credenciales de AWS.")
except ClientError as error:
    code = error.response["Error"]["Code"]
    raise SystemExit(f"❌ Error en S3: {code}.")

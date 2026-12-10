from contextlib import closing
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuración
bucket = "dwes-2627-demo"
region = "us-east-1"
key = "latencias_web.csv"

try:
    s3 = boto3.client("s3", region_name=region)
    
    # ========== LECTURA PARCIAL POR BYTES ==========
    # Leer los primeros 2000 bytes
    print("1️⃣ Leyendo primeros 2000 bytes...")
    response = s3.get_object(Bucket=bucket, Key=key, Range="bytes=0-1999")
    with closing(response["Body"]) as body:
        csv_text = body.read().decode("utf-8-sig")
    
    print(csv_text)
    print(f"\n✓ Leído: {response['ContentLength']} bytes\n")
    
    # ========== LECTURA DE PRIMERAS N LÍNEAS ==========
    print("-" * 60)
    print("2️⃣ Leyendo primeras 40 líneas...")
    # Estimamos ~150 bytes por línea
    response = s3.get_object(Bucket=bucket, Key=key, Range="bytes=0-5999")
    with closing(response["Body"]) as body:
        contenido = body.read().decode("utf-8-sig")
    
    lineas = contenido.split('\n')
    for i, linea in enumerate(lineas[:40], 1):
        print(f"{i:3d}: {linea}")
    
    # ========== INFO DEL ARCHIVO ==========
    print("-" * 60)
    info = s3.head_object(Bucket=bucket, Key=key)
    print(f"\n📊 Información del archivo:")
    print(f"   Tamaño total: {info['ContentLength']} bytes")
    print(f"   Última modificación: {info['LastModified']}")
    
except NoCredentialsError:
    raise SystemExit("❌ No se han encontrado credenciales de AWS.")
except ClientError as error:
    code = error.response["Error"]["Code"]
    raise SystemExit(f"❌ Error en S3: {code}.")

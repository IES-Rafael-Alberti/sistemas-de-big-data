import io
import csv
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuración
bucket = "dwes-2627-demo"
region = "us-east-1"
key = "latencias_web.csv"

def leer_csv_desde_s3(bucket, key, num_lineas=None, region="us-east-1"):
    """
    Lee un archivo CSV desde S3 línea a línea de forma eficiente.
    
    Args:
        bucket: Nombre del bucket S3
        key: Clave del objeto en S3
        num_lineas: Número de líneas a leer (None = todas)
        region: Región de AWS
    
    Yields:
        Lista de valores de cada línea (parse automático del CSV)
    """
    s3 = boto3.client("s3", region_name=region)
    response = s3.get_object(Bucket=bucket, Key=key)
    
    # Leer línea a línea usando csv.reader
    with io.TextIOWrapper(response["Body"], encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        
        for i, fila in enumerate(reader, 1):
            yield fila
            
            if num_lineas and i >= num_lineas:
                break

try:
    print("=" * 70)
    print("LECTURA DE CSV DESDE S3 - LÍNEA A LÍNEA")
    print("=" * 70)
    
    # ========== OPCIÓN 1: Leer líneas como listas (parsing automático) ==========
    print("\n📋 Opción 1: Lectura con parsing CSV automático")
    print("-" * 70)
    
    for i, fila in enumerate(leer_csv_desde_s3(bucket, key, num_lineas=10), 1):
        if i == 1:
            print(f"Encabezados: {', '.join(fila)}")
        else:
            print(f"Línea {i:2d}: {fila}")
    
    # ========== OPCIÓN 2: Leer como texto plano ==========
    print("\n" + "=" * 70)
    print("📋 Opción 2: Lectura como texto plano")
    print("-" * 70)
    
    s3 = boto3.client("s3", region_name=region)
    response = s3.get_object(Bucket=bucket, Key=key)
    
    with io.TextIOWrapper(response["Body"], encoding="utf-8-sig") as f:
        for i, linea in enumerate(f, 1):
            print(f"{i:3d}: {linea.rstrip()}")
            
            if i >= 10:
                break
    
    # ========== OPCIÓN 3: Procesar CSV con DictReader ==========
    print("\n" + "=" * 70)
    print("📋 Opción 3: Lectura con DictReader (acceso por columna)")
    print("-" * 70)
    
    response = s3.get_object(Bucket=bucket, Key=key)
    
    with io.TextIOWrapper(response["Body"], encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        
        for i, fila in enumerate(reader, 1):
            if i == 1:
                print(f"Columnas disponibles: {', '.join(fila.keys())}")
            
            # Mostrar solo primeras 5 líneas
            if i <= 5:
                print(f"Fila {i}: {dict(fila)}")
            elif i == 6:
                print("...")
                break
    
    print("\n" + "=" * 70)
    print(f"✓ Lectura completada desde s3://{bucket}/{key}")
    
except NoCredentialsError:
    raise SystemExit("❌ No se han encontrado credenciales de AWS.")
except ClientError as error:
    code = error.response["Error"]["Code"]
    raise SystemExit(f"❌ Error en S3: {code}.")

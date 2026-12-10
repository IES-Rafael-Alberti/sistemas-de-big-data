from contextlib import closing
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configuración
bucket = "dwes-2627-demo"
region = "us-east-1"
key = "latencias_web.csv"

# OPCIÓN 1: Leer un rango de bytes específico (ej: primeros 1KB)
def leer_rango_bytes():
    """Lee un rango específico de bytes del archivo S3"""
    try:
        s3 = boto3.client("s3", region_name=region)
        # Range: bytes=0-1023 lee del byte 0 al 1023 (primeros 1024 bytes)
        response = s3.get_object(Bucket=bucket, Key=key, Range="bytes=0-1023")
        with closing(response["Body"]) as body:
            contenido = body.read().decode("utf-8-sig")
        print("=== OPCIÓN 1: Primeros 1024 bytes ===")
        print(contenido)
        print(f"\n(Leído: {response['ContentLength']} bytes)")
    except ClientError as error:
        print(f"Error: {error.response['Error']['Code']}")

# OPCIÓN 2: Leer las primeras N líneas (más intuitivo)
def leer_primeras_lineas(num_lineas=40):
    """Lee las primeras N líneas del archivo"""
    try:
        s3 = boto3.client("s3", region_name=region)
        # Leemos un rango razonable y luego dividimos por líneas
        # Aproximamos: ~100 bytes por línea
        bytes_estimados = num_lineas * 100
        response = s3.get_object(
            Bucket=bucket, 
            Key=key, 
            Range=f"bytes=0-{bytes_estimados}"
        )
        with closing(response["Body"]) as body:
            contenido = body.read().decode("utf-8-sig")
        
        lineas = contenido.split('\n')[:num_lineas]
        print(f"\n=== OPCIÓN 2: Primeras {num_lineas} líneas ===")
        for i, linea in enumerate(lineas, 1):
            print(f"{i:3d}: {linea}")
        print(f"\n(Total de líneas mostradas: {len(lineas)})")
    except ClientError as error:
        print(f"Error: {error.response['Error']['Code']}")

# OPCIÓN 3: Leer rango de líneas específico (ej: líneas 10 a 30)
def leer_lineas_rango(linea_inicio=10, linea_fin=30):
    """Lee un rango específico de líneas"""
    try:
        s3 = boto3.client("s3", region_name=region)
        
        # Primero obtenemos el tamaño del archivo
        head = s3.head_object(Bucket=bucket, Key=key)
        tam_total = head['ContentLength']
        
        # Leemos desde el principio hasta al final para contar líneas
        response = s3.get_object(Bucket=bucket, Key=key)
        with closing(response["Body"]) as body:
            contenido = body.read().decode("utf-8-sig")
        
        lineas = contenido.split('\n')
        rango_lineas = lineas[linea_inicio:linea_fin+1]
        
        print(f"\n=== OPCIÓN 3: Líneas {linea_inicio} a {linea_fin} ===")
        for i, linea in enumerate(lineas[linea_inicio:linea_fin+1], linea_inicio):
            print(f"{i:3d}: {linea}")
        print(f"\n(Total de líneas mostradas: {len(rango_lineas)})")
    except ClientError as error:
        print(f"Error: {error.response['Error']['Code']}")

# OPCIÓN 4: Leer con parámetro personalizable
def leer_flexible(inicio_byte=0, fin_byte=2000):
    """Lee un rango flexible de bytes"""
    try:
        s3 = boto3.client("s3", region_name=region)
        response = s3.get_object(
            Bucket=bucket, 
            Key=key, 
            Range=f"bytes={inicio_byte}-{fin_byte}"
        )
        with closing(response["Body"]) as body:
            contenido = body.read().decode("utf-8-sig")
        
        print(f"\n=== OPCIÓN 4: Bytes {inicio_byte} a {fin_byte} ===")
        print(contenido)
        print(f"\n(Leído: {response['ContentLength']} bytes)")
    except ClientError as error:
        print(f"Error: {error.response['Error']['Code']}")

# OPCIÓN 5: Información sobre el archivo
def info_archivo():
    """Obtiene información del archivo sin leerlo completamente"""
    try:
        s3 = boto3.client("s3", region_name=region)
        response = s3.head_object(Bucket=bucket, Key=key)
        
        print(f"\n=== INFO DEL ARCHIVO ===")
        print(f"Tamaño: {response['ContentLength']} bytes")
        print(f"Última modificación: {response['LastModified']}")
        print(f"Content-Type: {response.get('ContentType', 'N/A')}")
    except ClientError as error:
        print(f"Error: {error.response['Error']['Code']}")

if __name__ == "__main__":
    print("=" * 60)
    print("LECTURA PARCIAL DE ARCHIVOS EN S3")
    print("=" * 60)
    
    info_archivo()
    
    # Descomenta la opción que quieras usar:
    
    # leer_rango_bytes()
    leer_primeras_lineas(40)
    # leer_lineas_rango(10, 30)
    # leer_flexible(0, 2000)

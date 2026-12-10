# Titanic: almacenamiento privado y verificación

**Sesión:** miércoles 2 de diciembre de 2026, 15:30–17:30, hora peninsular. Esta es la entrega de **SBD**, independiente de la de PIA; cada una se califica sobre 10.

## Objetivo y procedimiento

1. Localiza el original `03-machine-learning/03-practicas/titanic.csv` del repositorio de PIA. No lo edites. Su SHA-256 esperado es:

   `8331e5a2532f5fdb66153a8fc053df08a7dc9d2584f246c7fb1752f0a7139ca5`

2. En AWS Academy Learner Lab, inicia el laboratorio y accede a S3. Crea un bucket privado, manteniendo bloqueado el acceso público. También puedes reutilizar el bucket privado del jueves si sigue accesible: identifícalo en la entrega. No publiques el objeto.
3. Sube el CSV original, descárgalo y calcula su SHA-256; por ejemplo, en una terminal: `sha256sum titanic.csv`. Compara la huella descargada con la esperada. Si no coincide, no lo uses como archivo verificado: explica el resultado y vuelve a obtener el original.
4. Completa la plantilla `entrega.md` con operaciones, resultado y evidencia real. Para PIA utiliza el CSV descargado y verificado.

Si AWS no está disponible, documenta la incidencia y lo que realmente hayas conseguido hacer; no inventes un bucket, una subida ni una descarga. RustFS solo es alternativa si ya está habilitado y probado por el profesor; identifica claramente que es RustFS y no AWS. En PIA puedes continuar con la copia de respaldo del repositorio tras verificar su huella y documentar la incidencia, sin penalización en PIA por el fallo de AWS. En SBD se valora la evidencia realmente aportada, no operaciones de AWS supuestas.

Si no conoces RustFS, consulta la [guía de Amazon S3, RustFS y MinIO](../../arranque-ud2/UD2_Almacenamiento_Objetos_S3_RustFS_MinIO.md). Docker y Boto3 son una ampliación: **no hace falta instalarlos ni usarlos para esta entrega**.

## Entrega

En la tarea de SBD entrega **únicamente `entrega.md`** completado. No subas el CSV, credenciales, claves, tokens ni capturas que los contengan. La tarea de PIA se entrega por separado.

## Rúbrica (10 puntos)

| Criterio | Puntos |
|---|---:|
| Bucket privado creado o reutilizado e identificado; configuración de acceso público respetada y explicada | 2 |
| Subida del original y descarga: pasos y evidencia real identificables | 2 |
| Cálculo de SHA-256 del archivo descargado y comparación explícita con la huella esperada | 2 |
| Resultado y trazabilidad: origen, destino, comprobación e incidencias descritas con claridad y veracidad | 2 |
| Cumplimiento de privacidad: sin publicar datos ni revelar credenciales | 1 |
| Formato exacto: un único archivo llamado `entrega.md`, con los apartados solicitados | 1 |
| **Total** | **10** |

La puntuación de cada criterio depende de la evidencia presentada; una incidencia documentada no acredita por sí sola una operación no realizada.

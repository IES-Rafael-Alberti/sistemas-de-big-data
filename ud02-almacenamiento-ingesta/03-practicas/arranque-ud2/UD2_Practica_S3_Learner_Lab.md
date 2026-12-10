# UD2 · Crear un bucket privado y subir archivos a Amazon S3

En esta práctica vas a crear un **bucket privado**, subir dos archivos de prueba y comprobar que puedes recuperar uno desde la consola de AWS. Al terminar, eliminarás lo que hayas creado. No necesitas instalar nada.

> Empieza solo cuando el profesor confirme que podéis crear buckets en el Learner Lab. Si aparece `AccessDenied`, avisa y sigue la demostración: no cambies permisos ni desactives el bloqueo de acceso público.

## 1. Prepara dos archivos pequeños

- **`lecturas_servicio.csv`**: usa el CSV sintético de la práctica de ingesta de UD1. Si no lo tienes a mano, guarda estas líneas como `lecturas_servicio.csv` en un editor de texto:

  ```csv
  peticion_id,duracion_ms
  1,120
  2,245
  3,98
  ```

- **`nota-s3.txt`**: crea un archivo de texto que diga `Prueba de almacenamiento en S3`.

No subas nombres reales, correo, credenciales ni datos de otras prácticas.

## 2. Entra en AWS

1. En Canvas, abre **AWS Academy Learner Lab** y pulsa **Start Lab**.
2. Espera a que el indicador se ponga verde y pulsa **AWS** para abrir la consola.
3. Busca **S3** en la consola. Ten a mano la región indicada por el profesor.

## 3. Crea el bucket privado

1. En S3, pulsa **Create bucket** (Crear bucket).
2. Elige la región indicada y, si aparece un selector de tipo, elige **General purpose** (Uso general).
3. Escribe un nombre como `sbd-ud2-g03-k7m4`, cambiando el código de grupo y el sufijo. Usa minúsculas, números y guiones. Si el nombre ya está ocupado, cambia el sufijo.
4. Mantén **Block all public access** activado, las **ACL desactivadas** y el **versionado desactivado**. Deja el cifrado predeterminado con claves gestionadas por S3 (**SSE-S3**).
5. Pulsa **Create bucket** y comprueba que aparece el nombre exacto en el listado.

## 4. Sube y comprueba los archivos

1. Abre **tu bucket** y entra en **Objects** (Objetos).
2. Pulsa **Upload** (Cargar) → **Add files** (Añadir archivos). Selecciona el CSV y el TXT. No cambies permisos ni la clase de almacenamiento.
3. Pulsa **Upload** al pie de la pantalla. Espera a que se confirme la carga de los dos archivos.
4. Vuelve a **Objects**. Deben aparecer los dos nombres y sus tamaños. En S3, cada archivo subido es un **objeto** y su nombre en el bucket es su **clave**. Por ejemplo: `lecturas_servicio.csv`.
5. Selecciona el CSV y pulsa **Download** (Descargar). Ábrelo desde Descargas y compara la cabecera y una fila con el original. No necesitas hacerlo público para descargarlo desde tu consola.

## 5. Limpia antes de salir

1. Comprueba que estás en **el bucket que acabas de crear**. Selecciona solo tus dos objetos, pulsa **Delete** y confirma lo que pida la consola.
2. Comprueba que el bucket queda vacío. Vuelve al listado de buckets, selecciona el tuyo, pulsa **Delete** y confirma escribiendo su nombre si se solicita. Verifica que ya no aparece.
3. Si no puedes borrar algún recurso, avisa al profesor antes de salir. En Learner Lab, pulsa **End Lab**. Cerrar la pestaña no sustituye esta limpieza.

**Para cerrar:** ¿qué has comprobado al descargar el CSV? ¿Has podido ver en qué nodos están las copias, como en el ejercicio de HDFS? Apunta las respuestas en dos frases: se evalúan.

[Documentación de AWS: primeros pasos con Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GetStartedWithS3.html).

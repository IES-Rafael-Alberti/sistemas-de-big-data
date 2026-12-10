# Rúbrica provisional de evaluación (C/P/N) — S3 por consola (UD2)

> **Práctica de aula · SBD UD2 · arranque con AWS Academy Learner Lab**
>
> Esta rúbrica es **provisional**: sirve para revisar el proceso y recoger evidencias de la primera parte (S3 vía consola). **No asigna nota numérica**: se evalúa con los niveles C/P/N de la tabla. La entrega en Moodle la fija el profesor.
>
> La extensión voluntaria con Python/Boto3 queda **fuera de esta rúbrica**: se valora solo lo hecho por consola.

---

## Niveles

| Nivel | Significado |
|---|---|
| **C** — Conseguido | Realiza la acción de forma autónoma y explica por qué. |
| **P** — En proceso | Lo consigue con alguna indicación o necesita revisar el procedimiento. |
| **N** — Necesita apoyo | No llega a completarlo aunque se le guíe, o el resultado es incorrecto. |
| **—** | No aplica: sin acceso al laboratorio o bloqueado por `AccessDenied`; se valora la alternativa propuesta (demo o descripción oral). |

---

## Criterios

| # | Criterio | C | P | N | — |
|---|---|---|---|---|---|
| 1 | **Preparación de archivos.** Crea `lecturas_servicio.csv` y `nota-s3.txt` sin datos personales, correos ni credenciales. | Ambos archivos listos y correctos | Uno correcto o con datos innecesarios | No prepara los archivos o incluye datos sensibles | Sin acceso al equipo |
| 2 | **Acceso a la consola.** Abre S3 en la consola de AWS dentro del Learner Lab y anota la región indicada. | Accede solo y anota la región | Accede con ayuda | No llega a S3 | Lab no disponible |
| 3 | **Bucket privado.** Crea un bucket con nombre único, en la región indicada, tipo **General purpose**, con *Block all public access* activado, ACL desactivadas, versionado desactivado y cifrado SSE-S3. | Configuración correcta y justificada | Pequeño error que no compromete la privacidad | Bucket público o configuración insegura | `AccessDenied` sin alternativa |
| 4 | **Carga de objetos.** Sube los dos archivos sin cambiar permisos ni clase de almacenamiento y anota los nombres exactos (claves) de los objetos. | Ambos objetos subidos con nombres correctos | Subida parcial o nombres desordenados | No sube objetos o altera permisos | Sin acceso a S3 |
| 5 | **Verificación por acceso autenticado.** Descarga el CSV desde la consola, lo abre y compara contenido con el original. | Descarga y compara correctamente | Descarga pero no compara | No descarga o intenta hacerlo público | `AccessDenied` documentado |
| 6 | **Limpieza.** Borra los dos objetos, luego el bucket vacío, y finalmente pulsa **End Lab**. | Limpieza completa y verificada | Olvida algún paso menor | No limpia o abandona el lab encendido | Lab cerrado por otro motivo |
| 7 | **Higiene de la evidencia.** No incluye identificadores de cuenta, correo, credenciales ni tokens, ni en texto ni en imágenes. | No expone datos sensibles | Necesita ayuda para revisar la evidencia antes de compartirla | Expone datos sensibles | — |

> **Nota sobre `AccessDenied`:** si la consola muestra `AccessDenied` por restricciones del laboratorio, el alumno/a no recibe penalización. Debe avisar al profesor, seguir la demostración y entregar la descripción de lo que habría hecho.

---

## Documento de evidencias

Rellena un único documento con los datos reales de la sesión. Si un paso quedó bloqueado, indica cuál y no inventes los datos que no pudiste obtener. Puedes usar solo texto: las capturas son opcionales y no cambian el resultado.

### Identificación del bucket

- **Nombre exacto del bucket:** `______________________________________________`
- **Región elegida:** `______________________________________________`
- **Tipo de bucket:** General purpose (por defecto en el asistente)

### Objetos subidos

- **Nombres exactos de los objetos en S3 (claves):**
  1. `______________________________________________`
  2. `______________________________________________`
- **Tamaño aproximado de cada objeto:** `______________________________________________`

### Configuración de acceso y seguridad

- **Bloqueo de acceso público:** Activado / Desactivado *(se espera: activado)*
- **ACL de objetos:** Desactivadas / Activadas *(se espera: desactivadas)*
- **Versionado:** Desactivado / Activado *(se espera: desactivado)*
- **Cifrado:** SSE-S3 (predeterminado) / Otro: `__________________`
- **¿Se ha modificado alguna política de bucket o permiso especial?** Sí / No
  - Si es sí, indica qué opción se cambió y por qué, sin pegar políticas ni credenciales. Si no cambiaste nada, escribe «Ninguna; mantuve la configuración predeterminada».
- **Acceso desde fuera de la consola:** si se probó, indica el método autenticado empleado (por ejemplo, Python después de la demostración), sin compartir claves, enlaces firmados ni tokens. Si no se probó, escribe «No probado». Esto no puntúa.

### Distinción entre acceso autenticado y público

- **¿Se ha habilitado el acceso público a algún objeto o al bucket?** Sí / No *(se espera: no)*
- **¿Cómo se ha descargado el CSV?**
  - [ ] Desde la consola de AWS estando autenticado/a (acceso autenticado)
  - [ ] No se ha podido descargar por `AccessDenied` (sin penalización; indicar abajo)
- **Breve explicación:** Tanto la consola como un cliente externo pueden acceder con autenticación y los permisos adecuados. No debes hacer público el bucket para esta práctica.

### Verificación

- **Contenido comprobado al descargar el CSV:**
  - Cabecera: `______________________________________________`
  - Una fila de ejemplo: `______________________________________________`
- **¿Coincide con el archivo original?** Sí / No / Parcialmente
- **Respuesta a la pregunta de cierre:** *¿Qué has comprobado al descargar el CSV? ¿Has podido ver en qué nodos están las copias, como en HDFS?*
  - `______________________________________________`
  - `______________________________________________`

### Limpieza

- [ ] Objetos borrados del bucket
- [ ] Bucket borrado del listado de S3
- [ ] Laboratorio finalizado con **End Lab**
- **Observaciones si no se ha podido limpiar algo:** `______________________________________________`

### Capturas de pantalla (opcional, máximo 1 o 2 útiles)

> Si adjuntas capturas, recórtalas para que no se vean identificadores de cuenta ni correos electrónicos. No captures el panel **AWS Details** ni muestres credenciales, tokens o enlaces firmados.

1. (Espacio para imagen: listado de objetos del bucket o pantalla de creación del bucket)
2. (Espacio para imagen: confirmación de limpieza o detalle de configuración de acceso público)

### Alternativa en texto (equivalente a las capturas)

Si no adjuntas imágenes, anota lo que comprobaste en la consola, sin identificadores de cuenta ni credenciales:

```text
# Ejemplo (sustituir por los datos reales)
Bucket name: sbd-ud2-g03-k7m4
Region: eu-west-1
Objects: lecturas_servicio.csv, nota-s3.txt
Public access: Block all public access enabled
```

---

## Registro rápido para el docente

| Alumno/a | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Observaciones |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |

---

## Notas para el alumnado

- **No actives el acceso público** ni desactives el bloqueo de acceso público. La configuración por defecto es válida y segura.
- **No escribas tu correo, ID de cuenta ni ninguna credencial** en las capturas ni en el documento.
- Si aparece `AccessDenied`, **no es un fallo tuyo**: avisa al profesor y sigue con la demostración. Entrega lo que puedas documentar.
- La práctica termina cuando has limpiado los recursos y pulsado **End Lab**. Cerrar la pestaña no es suficiente.
- Cualquier extensión con Python/Boto3 es voluntaria y no se incluye en esta revisión.

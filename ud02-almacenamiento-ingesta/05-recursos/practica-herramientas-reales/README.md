# Práctica "Herramientas reales": Airbyte + AWS Academy

> **Nota de transición:** la práctica GUI de Airbyte citada a continuación se
> conserva como histórico en
> `ud02-almacenamiento-ingesta/90-archivo/airbyte-antiguo/practica-airbyte-gui-proxmox-original.md`.
> Las instrucciones de Airbyte de este documento quedan como referencia, no
> forman parte de la ruta principal. AWS se revisará por separado.

> **Propósito**: Contraste curricular — los mismos conceptos ELT que ya practicaron con dlt,
> ahora con herramientas del mundo real. Ampliación optativa; cualquier calificación
> dependerá de que se publique una tarea con criterios explícitos.
>
> Docente: Airbyte se asume ya instalado en un servidor (EC2). Antes de
> impartir UD2 solo hay que validar acceso, conectores y destino Postgres.
> (Proxmox queda descartado: sin mantenimiento y no usado para cargas tan pesadas.)
> AWS Academy se deja preparado, aunque su ejecución dependerá de permisos y
> disponibilidad del laboratorio.

---

## Estructura

| Documento | Contenido |
|-----------|-----------|
| `90-archivo/airbyte-antiguo/practica-airbyte-gui-proxmox-original.md` | Práctica Airbyte GUI conservada como histórico. |
| `aws-ingesta-serverless.md` | Práctica AWS S3 + Glue + Athena. Contraste cloud ELT. |
| `README.md` (este) | Visión general + notas de montaje para el docente. |

## Prerrequisitos

### Airbyte (servidor EC2)

Para la práctica GUI descrita originalmente, Airbyte **no se instala durante la
sesión**: se parte de un servidor ya preparado por el docente o el departamento
(EC2). La variante de instalación por el alumnado está archivada y requiere
adaptación y validación antes de asignarla.

> ⚠️ **Versión vigente: Airbyte 2.6**, que se instala con `abctl` (Kubernetes).
> La guía antigua de Docker Compose con Airbyte 0.50.50 está obsoleta y no es
> usable (imágenes no disponibles, dependencias rotas). No intentar
> reproducirla. Para máquinas poco dimensionadas usar
> `abctl local install --low-resource-mode` (2 CPUs + 8 GB; ajusta peticiones
> a 0 y desactiva Connector Builder desde abctl v0.26.0). No fiable con 4 GB.

Validación mínima antes de clase:

- URL accesible desde el aula: `http://<ip-o-dominio>:8000` o la ruta definida.
- Credenciales de acceso preparadas para alumnado o grupos.
- Conectores disponibles: **File** como origen y **Postgres** como destino.
- Volumen o ruta accesible para los CSV/JSONL de la práctica Medallion, o bien
  alternativa HTTP/S3 si el conector File no puede leer ficheros locales.
- Postgres accesible desde Airbyte con base de datos, usuario y esquema creados.

Configuración recomendada de Postgres:

| Campo | Valor orientativo |
|-------|-------------------|
| Host | IP/nombre del servidor Postgres visible desde Airbyte |
| Port | `5432` |
| Database | `sbd_airbyte` |
| Username | `airbyte_sbd` |
| Default schema | `bronze` |
| SSL mode | `disable` en red local controlada; `require` si hay exposición de red |

> Usar un usuario dedicado, no el superusuario `postgres`. Es más realista y
> evita que una práctica de aula tenga privilegios innecesarios.

### AWS Academy

- Laboratorios AWS Academy preparados o solicitados para el módulo SBD.
- Acceso a consola AWS con permisos para S3, Glue, Athena (IAM básico).
- Alumnos: cada uno con su cuenta AWS Academy (o una cuenta compartida
  por grupo).
- Servicios usados: S3, Glue Crawler, Glue Data Catalog, Athena.

> Si AWS Academy no ofrece los permisos necesarios, la práctica se convierte en
> demo guiada o análisis comparativo. La ruta principal de UD2 no depende de AWS.

---

## Secuencia recomendada

1. Los alumnos hacen la práctica principal con dlt (Ruta A).
2. Al final, el docente propone: *"Ahora veamos cómo se hace esto mismo
   con herramientas que se usan en empresa"*.
3. **Bloque Airbyte** (30-40 min si el servidor responde):
   - Entrar a la GUI.
   - Configurar source CSV/JSONL y destino Postgres.
   - Ejecutar sync y ver los datos.
   - Responder preguntas de comparación.
4. **Bloque AWS** (45-60 min si los labs están operativos):
   - Subir los mismos CSVs a S3.
   - Ejecutar Glue Crawler.
   - Consultar con Athena.
   - Responder preguntas de comparación.
5. Debate final: ¿cuándo usas dlt? ¿cuándo Airbyte? ¿cuándo AWS? ¿qué
   implicaciones de coste, aprendizaje, infraestructura tiene cada uno?

---

## Variante EC2 (opcional, ampliación)

Sí: existe material para **desplegar Airbyte en EC2 y hacer una ingesta desde
esa instancia**. Se conserva como ampliación opcional, fuera de la ruta
principal dlt/Kafka:

- La guía antigua completa de instalación y carga se archivó en
  `90-archivo/airbyte-antiguo/005-IntegracionTransferenciaDatos-II_Actividades-abctl-original.md`;
  cubre Airbyte OSS con `abctl` y una ingesta hacia MinIO.
- Las notas de despliegue EC2 están en
  `03-practicas/Tareas/005/_profesor/operativa/ec2-airbyte.txt` (material
  docente, no disponible en la copia pública del alumnado).
- La práctica interactiva de GUI/ingesta a Postgres se conserva como histórico
  en `90-archivo/airbyte-antiguo/practica-airbyte-gui-proxmox-original.md`;
  estaba diseñada para Proxmox, por lo que hay que adaptar sus pasos al destino
  EC2 antes de proponerla.

Esta ampliación es individual y solo para quien vaya muy bien y termine pronto;
no forma parte del recorrido común ni debe retrasar la práctica principal.
El encargo de preparar y validar esta ampliación está abierto. La instancia de
referencia (t3.large, 50 GB) y la versión Airbyte 2.6 con `abctl` constan en
notas docentes, pero no se ha confirmado aquí la creación/prueba de la instancia,
la instalación ni una ingesta desde EC2. Antes de asignarla hay que comprobar
recursos y coste, fijar origen/destino y datos, y validar también parada y
limpieza. Lo más interesante como ampliación sería comparar conectores y flujo
de ingesta con dlt, no repetir la carga principal.

**Recursos de la instancia:** verificar CPU, RAM y disco para que no se quede
corta (referencia: t3.large + 50 GB). Airbyte dispone de un modo de bajos
recursos para máquinas poco dimensionadas:
`abctl local install --low-resource-mode`. Permite funcionar con 2 CPUs y 8 GB
RAM (frente a 4+ CPUs y 8 GB recomendados para rendimiento óptimo): ajusta las
peticiones de CPU y memoria de todos los trabajos a 0 y desactiva el
Connector Builder (inaccesible desde abctl v0.26.0 en este modo). Limitación:
no es fiable en máquinas de 2 CPUs con solo 4 GB; se recomienda al menos
8 GB de RAM y no está pensado para cargas de producción intensivas. Revisar
antes de impartir.

## Notas de montaje (uso interno del docente)

| Elemento | Estado | Quién |
|----------|--------|-------|
| Servidor EC2 con Airbyte | Supuesto de partida | Docente/departamento |
| Acceso Airbyte probado desde aula | Pendiente | Docente |
| Postgres destino creado y probado | Pendiente | Docente |
| AWS Academy labs verificados | Pendiente | Docente |
| Datos de prueba generados | ✅ Hecho | Script Medallion |
| Documentos de práctica | ✅ Hecho | Este directorio |

---

## Histórico

| Fecha | Cambio |
|-------|--------|
| 2026-06-21 | Se fija Postgres como destino Airbyte y se explicita que Airbyte ya está instalado en Proxmox. |
| 2026-06-18 | Creación del directorio y documentos de práctica. |

# Material Airbyte archivado

Este material usaba **Airbyte** (versiones 0.50.50 y anteriores) como herramienta
ELT principal. Se ha reemplazado por **dlt** como Ruta A de la práctica de
integración (ver `03-practicas/Tareas/005/00-Integracion_y_calidad/`).

## Contenido

### Originales conservados antes de preparar la ruta con dlt

Los siguientes archivos se han trasladado **sin modificar su contenido**.
Se conservan como referencia histórica, fuera de la ruta principal de clase; su
uso posterior dependerá de los objetivos y de la infraestructura disponible.

| Archivo | Procedencia anterior |
|---|---|
| `UD2_02_Ingesta_scripts_y_Airbyte-original.md` | `01-teoria/UD2_02_Ingesta_scripts_y_Airbyte.md` |
| `005-IntegracionTransferenciaDatos-II_Actividades-abctl-original.md` | `01-teoria/005-IntegracionTransferenciaDatos-II_Actividades.md` |
| `practica-airbyte-gui-proxmox-original.md` | `05-recursos/practica-herramientas-reales/airbyte-comparativa.md` |
| `005-IntegracionTransferenciaDatos-original.md` | `01-teoria/005-IntegracionTransferenciaDatos.md`, antes de la revisión selectiva |

### Archivo anterior

| Archivo | Original |
|---------|----------|
| `005-IntegracionTransferenciaDatos-II_Actividades.md` | Tasks/005/ (II - Airbyte Cloud) |
| `005-IntegracionTransferenciaDatos-III_ActividadAmpliada.md` | Tasks/005/ (III - Airbyte + Redpanda) |
| `005-IntegracionTransferenciaDatos-IV-EC2.md` | Tasks/005/ (IV - EC2 annex) |
| `historico/` | Tasks/005/_profesor/historico/ (versiones descartadas) |

## Razón del archivado

- Airbyte 0.50.50 está deprecado. La versión 1.0+ requiere Kubernetes.
- dlt (`pip install dlt`) es más ligero, Python-nativo y didáctico.
- La práctica consolidada (`00-Integracion_y_calidad/`) ahora usa dlt como Ruta A.

## Material que se conserva en Tareas/005

- `00-Integracion_y_calidad/` — práctica consolidada (Ruta A: dlt, Ruta B: Python + DuckDB)
- `_profesor/operativa/airbyte_docker_compose.md` — documentación de la alternativa Airbyte (referencia)
- `_profesor/operativa/ec2-airbyte.txt` — notas de despliegue Airbyte en EC2

La ampliación futura prevista ya no se considera un simple contraste GUI:
consiste en que el alumnado despliegue Airbyte 2.6 con `abctl` en una instancia
EC2, realice una ingesta desde allí y cierre/limpie el recurso. El dimensionado
anotado (t3.large, 50 GB; modo reducido con 2 CPU y 8 GB RAM) es una referencia
por validar, no una garantía de que Learner Lab permita crearla o sostenerla.
La instancia, instalación, conectores, ingesta y limpieza siguen pendientes de
ensayo antes de publicar un enunciado.
- `_profesor/redpanda-python/` — scripts de Redpanda (todavía válidos)

# Entorno local para el hito de Kafka y CDC

Este laboratorio de un solo broker usa datos sintéticos, KRaft y un conector
Debezium para PostgreSQL. No requiere ZooKeeper, un destino S3 ni un conector
*sink*. Ejecuta los pasos desde esta carpeta. No reutilices estas credenciales
de demostración ni expongas los puertos fuera de tu equipo.

1. Arranca el entorno y comprueba el estado:

   ```sh
   docker compose up -d
   docker compose ps
   ```

2. Solo en un entorno nuevo, crea la tabla y carga el CSV **ya preparado en el
   hito 1**, con encabezado `venta_id,fecha,comercio_id,comercio,zona_id,unidades,importe`
   en ese orden. No vuelvas a generar datos:

   ```sh
   docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U lab -d turismo < ventas.sql
   docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U lab -d turismo \
     -c '\copy public.ventas FROM STDIN WITH (FORMAT csv, HEADER true)' < /ruta/al/snapshot.csv
   docker compose exec -T postgres psql -U lab -d turismo -c 'SELECT count(*) FROM public.ventas;'
   ```

3. Crea el topic y comprueba que Connect responde antes de registrar el conector:

   ```sh
   docker compose exec kafka /opt/kafka/bin/kafka-topics.sh \
     --bootstrap-server kafka:9092 --create --if-not-exists \
     --topic turismo.public.ventas --partitions 3 --replication-factor 1
   curl --fail --silent --show-error http://localhost:18083/connectors
   curl --fail --silent --show-error -H 'Content-Type: application/json' \
     --data-binary @connector.json http://localhost:18083/connectors
   curl --fail --silent --show-error http://localhost:18083/connectors/turismo-ventas/status
   ```

   Si el primer `curl` no conecta durante el arranque, espera a que se
   inicialice Connect y comprueba sus logs con `docker compose logs connect`.
   No vuelvas a registrar el conector si ya aparece en la lista.

4. Comprueba que conector y tarea están `RUNNING`. Lee el topic desde el
   principio y verifica el recuento del snapshot inicial antes de mutar datos.
   El broker interno es `kafka:9092`; un consumidor Python ejecutado en tu
   equipo usa `localhost:19092`. La clave JSON contiene `venta_id`; los eventos
   de snapshot llevan `op=r` y los borrados llevan `op=d` y `after=null`.
   Usa la clave del mensaje para borrar: con esta configuración, `before` no
   es una copia completa de la fila. La fecha de PostgreSQL llega como días desde
   1970-01-01 y el importe decimal como texto: normalízalos antes de validar.

   ```sh
   docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh \
     --bootstrap-server kafka:9092 --topic turismo.public.ventas --from-beginning \
     --property print.key=true --timeout-ms 5000
   ```

`docker compose down` para el laboratorio sin borrar los volúmenes. Durante la
prueba de recuperación, reinicia **el consumidor**, no borres volúmenes ni
crees de nuevo el conector. No hay alta disponibilidad con un solo broker.

CREATE TABLE public.ventas (
    venta_id varchar PRIMARY KEY,
    fecha date NOT NULL,
    comercio_id varchar NOT NULL,
    comercio varchar NOT NULL,
    zona_id varchar NOT NULL,
    unidades integer NOT NULL,
    importe numeric(12,2) NOT NULL
);

CREATE PUBLICATION turismo_ventas FOR TABLE public.ventas;

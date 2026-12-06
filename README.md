# Proyecto 2 - ITACA

## Descripción y objetivo

Lo mismo que el proyecto 1, el objetivo será construir un **dashboard** (cuadro de mandos) de análisis académico usando **Power BI**. Pero esta vez utilizaremos una fuente de datos **relacional** en lugar de **documental**. El objetivo será practicar un *pipeline* completo con otro paradigma de origen de datos habitual en proyectos.

## Arquitectura

Usaremos una arquitectura **Batch**.

Tecnologías usadas:
- PostgreSQL
- Spark
- Airflow
- Power BI
- MinIO

```mermaid
graph LR
    A[Fuente de datos con PSYCOPG2 + PostgreSQL] --> B[Data Lake]
    B --> C[ETL con Spark]
    C --> D[Automatización del pipeline]
    D --> E[Dashboard]
    E --> F[Modelo predictivo]
```

## Fuentes de datos

Las mismas cuatro tablas pero esta vez servidas por una base de datos **PostgreSQL** (réplica de ITACA) a la que se accede vía **PSYCOPG2** en lugar de ficheros **XML**:
- Alumnos
- Contenidos
- Calificaciones
- Cursos

| Tabla | Contenido | Campos Clave |
| --- | --- | --- |
| Alumnos | Un registro por alumno y año académico | Anyo, nia, sexo, nacionalidad, provincia, municipio, ensenanza, curso, grupo, turno, linea,modalidad, repite, estado_matricula, tipo_matricula, fecha_matricula, fecha_ingreso_centro |
| Contenidos | Módulos que se imparten en cada curso | Anyo, codigo, nombre_cas, nombre_val, ensenanza, curso |
| Calificaciones | Nota de cada alumno en cada módulo y evaluación | Anyo, evaluacion, alumno, ensenanza, curso, contenido,bloque_contenido, nota_numerica, tipo_nota |
| Cursos | Catálogo jerarquico de cursos y ciclos formativos | Anyo, codigo, nombre_cas, nombre_val, abreviatura, ensenanza, padre |


| Fuente | URL / Origen | Formato | Frecuencia actualización | Licencia | Última ingesta |
| --- | --- | --- | --- | --- | --- |
| PostgreSQL vía PSYCOPG2 | Itaca | Tablas SQL | Única | No Aplica | 31/10/2026 |


>[!NOTE]
La tabla de arriba no es definitivo, se irá actualizando a medida que avance el proyecto.

**Autenticación:** usuario y contraseña de PostgreSQL. La ingesta usa `lectura_bigdata`, con permisos únicamente de `SELECT`, y lee las credenciales de un fichero `.env` no versionado. La plantilla está en `.env.example`.

## Estructura del repositorio

Estas son las carpetas del repositorio:

| Carpeta | Contenido |
| --- | --- |
| dashboard | Sin contenido |
| etl | Sin contenido |
| ingesta | Script de ingesta |
| data/raw | Resultados de la ingesta |
| docs/img | Carpeta donde se guarda las imágenes del markdown |
| datalake/ | Scripts del datalake |

## Entorno

### Anclar la versión de python del entorno

Usamos pyenv para que siempre use la misma versión:
`pyenv local 3.14.4`

### Crear el entorno

Usaremos un entorno aislado para no tener conflictos con los paquetes.
`python -m venv .venv`

Lo activamos con:
`source .venv/bin/activate`

Lo desactivamos escribiendo `deactivate` en la terminal.

### Requisitos del proyecto

Los requisitos están recogidos en **requirements.txt**. Se instala con:
`pip install -r requirements.txt`

### Como desplegar el entorno

Con el **.env.example** que nos descargaremos, lo copiamos al que utiliza el repositorio y cumplimentamos los datos que sean necesarios.
`cp .env.example .env`

Levantamos los contenedores en modo *detached* con:
`docker compose up -d`

Para mirar que contenedores tenemos:
`docker compose ps`

Para parar el contenedor con:
>[!WARNING]
Perderemos los datos que no estén guardados en volumenes persistidos

`docker compose down`

### Crear usuario de solo lectura en Postgres

Entrando como administrador en la base de datos ejecutamos la siguiente query:
```sql
CREATE USER lectura_bigdata WITH PASSWORD '<contraseña>';

GRANT CONNECT ON DATABASE itaca TO lectura_bigdata;

GRANT USAGE ON SCHEMA public TO lectura_bigdata;

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM lectura_bigdata;

GRANT SELECT ON TABLE
    alumnos,
    calificaciones,
    cursos,
    contenidos,
    grupos
TO lectura_bigdata;
```

## Como subir los datos al Data Lake

Con el contenedor de MinIO levantado (`docker compose up -d minio`), creamos el bucket la primera vez:

```bash
docker exec -it bigdata-minio-p2 sh -c 'mc alias set local http://localhost:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" && mc mb local/datalake'
```

Y ejecutamos desde la raíz del proyecto en este orden:

```bash
python datalake/subir_raw.py        # sube los 4 JSON de data/raw a raw/itaca particionados por anyo
python datalake/generar_trusted.py  # convierte la última versión de raw/itaca a Parquet en trusted/itaca
```

Si un fichero ya existe en `raw` no se sobrescribe. Para comprobar el resultado:
- Consola web de MinIO (Silo) en `http://localhost:9005`
- Árbol del bucket con `docker exec -it bigdata-minio-p2 mc tree local/datalake`

## Bitácora de prácticas

> Cumplimentar al finalizar la práctica

### Bloque 0 - Entorno

- Objetivo: Crear la estructura del proyecto
- Pasos realizados: 
    1. Crear el repo en github
    2. Crear un repositorio local
    3. Enlazar el repositorio local con el remoto
- Problemas encontrados y solución: Ningún problema
- Resultado: ![Repositorio](docs/img/Repositorio.png)

### Bloque 1 - Ingesta batch

- Objetivo: Conectarse a PostgreSQL y obtener los campos de las tablas alumnos, cursos, calificaciones y contenidos y persistirlo en un .json
- Pasos realizados:
    1. Crear el usuario de solo lectura y guardar las credenciales en el .env
    2. Escribir ingesta_itaca_bd.py con `conectar`, `extraer_tabla`, `guardar` y `anonimizar_nia`
    3. Limitas las columnas extraídas con el diccionario `TABLAS`
    4. Sustituir el NIA por su hash en `alumnos` y `calificaciones`
    5. Añadir manejo de errores, cerrar siempre la conexión, registrar el error y salir del script
    6. Ejecutar la ingesta con `python ingesta/ingesta_itaca_bd.py` 
- Problemas encontrados y solución: Ver [Incidencias resueltas](#incidencias-resueltas)
- Resultado: ![Resultado ingesta](docs/img/Ingesta.png) ![Script en ejecución](docs/img/Ejecución.png)

### Bloque 2 - Bases de datos NoSQL

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]

### Bloque 3 - Data Lake

- Objetivo: Desplegar un **MinIO (Silo)** propio para el proyecto y organizar los datos de ITACA (extraídos de PostgreSQL) en las zonas **raw** (JSON) y **trusted** (Parquet) particionados por `anyo`.
- Pasos realizados:
  1. Añadir el servicio `minio` (`pgsty/silo:latest`) al `docker-compose.yml` en los puertos `9004`/`9005` con volumen `minio-p2-data` y levantar el contenedor
  2. Configurar el alias de `mc` dentro del contenedor y crear el bucket `datalake`
  3. Añadir `MINIO_PASSWORD` al `.env` y `.env.example`, instalar `boto3` y `pyarrow` y comprobar la conexión con `datalake/verificar_conexion.py`
  4. Crear `datalake/subir_raw.py` para leer los 4 JSON planos (`data/raw/<tabla>_<fecha>.json`), repartirlos por `anyo` y subirlos a `raw/itaca` sin sobrescribir si ya existen
  5. Crear `datalake/generar_trusted.py` para leer el último JSON de cada partición en `raw/itaca`, convertirlo a Parquet (Snappy) en memoria y subirlo a `trusted/itaca`
  6. Verificar la estructura y tamaños con `mc tree`, `mc du` y la consola web
- Problemas encontrados y solución: Sin incidencias
- Resultado: Bucket `datalake` desplegado en `bigdata-minio-p2` con 20 objetos en `raw/itaca` y 20 en `trusted/itaca` (4 tablas x 5 años) pasando de **27,6 MB** a **0,6 MB** (**97,7%** menos).

Consola web de MinIO y bucket `datalake`:
![Web MinIO](docs/imagenes_bloque3/web_minio.png)
![Consola web](docs/imagenes_bloque3/consola_web.png)

#### Árbol de zonas y particiones
1. Estructura completa en MinIO (`mc tree local/datalake`)
![Árbol del bucket](docs/imagenes_bloque3/mc_tree.png)

2. Primera y segunda ejecución de `subir_raw.py` (en la segunda no sobrescribe ningún objeto en `raw`)
![Primera ejecución subir_raw](docs/imagenes_bloque3/primera_subir_raw.png)
![Segunda ejecución subir_raw](docs/imagenes_bloque3/segunda_subir_raw.png)

#### Particionado (`anyo` vs `fecha`)
- Se particiona por **`anyo`** (`anyo=2021` a `anyo=2025`) porque los análisis académicos de ITACA filtran por curso escolar. Se descarta particionar por fecha de ingesta para evitar mezclar todos los años o generar particiones desiguales.
- La fecha de ingesta (`2026-10-31`) se conserva en el nombre del JSON en `raw` (`<tabla>_2026-10-31.json`) para que futuras extracciones de PostgreSQL convivan sin pisar las anteriores.

#### Comparativa raw (JSON) vs trusted (Parquet)

Solo se convierte el formato a Parquet Snappy; la limpieza y el tipado definitivo quedan para Spark en el Bloque 4.

| Tabla | Registros | raw (JSON) | trusted (Parquet) | Reducción |
| --- | --- | --- | --- | --- |
| alumnos | 7.193 | 3.012 KB | 169 KB | 94,4% |
| calificaciones | 106.814 | 24.780 KB | 391 KB | 98,4% |
| contenidos | 1.688 | 342 KB | 62 KB | 81,8% |
| cursos | 413 | 84 KB | 36 KB | 57,1% |
| **Total** | **116.108** | **27,6 MB** | **0,6 MB** | **97,7%** |

- **calificaciones** es la que más reduce (98,4%) porque tiene muchas filas y columnas con valores muy repetidos (`anyo`, `evaluacion`, `curso`, `tipo_nota`).
- **cursos** es la que menos reduce (57,1%) porque tiene pocas filas (413) con textos distintos y los metadatos fijos del formato Parquet pesan proporcionalmente más.

![Ejecución generar_trusted](docs/imagenes_bloque3/ejecutar_generar_trusted.png)
![Detalle tamaños raw](docs/imagenes_bloque3/detalle_raw.png)
![Detalle tamaños trusted](docs/imagenes_bloque3/detalle_trusted.png)

### Bloque 4 - Procesamiento con Spark

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]

<!--
### Bloque 5 - Streaming con Kafka

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]
-->

<!--
### Bloque 6 - FIWARE e IoT

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]
-->

### Bloque 7 - Orquestación, calidad y gobierno

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]

| Nombre | Ubicación | Descripción | Esquema | Frecuencia | Responsable | Sensibilidad |
| --- | --- | --- | --- | --- | --- | --- |
| [tabla] | [ruta / colección] | [] | [] | [] | [] | [baja / media / alta] |

### Bloque 8 - Visualización

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]

### Bloque 9 - Inteligencia Artificial

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [tabla de métricas]

<!--
### Bloque 10 - Nube

- Objetivo: [ ]
- Pasos realizados: [ ]
- Problemas encontrados y solución: [ ]
- Resultado: [ ]
-->

### Decisiones técnicas

Las 2–3 decisiones de diseño más importantes, con la alternativa descartada. Te servirán para la defensa (Bloque 11, apartado 3).

| Decisión | Alternativa descartada | Motivo |
| --- | --- | --- |
| Cambiar SELECT * por SELECT columnas específicas | SELECT * | Con SELECT * obtenía todas las columnas, con SELECT columna obtenía las que me interesaban, que son las del enunciado |
| Contenedor MinIO propio para P2 en puertos `9004`/`9005` (`bigdata-minio-p2`) | Compartir el contenedor de P1 o P4 | Mantener cada repositorio aislado y poder levantar los proyectos a la vez sin choques de puertos |
| Particionar `raw` y `trusted` por `anyo` | Particionar por fecha de ingesta o no particionar | Las consultas de ITACA filtran por curso escolar y permiten a Spark leer solo los años necesarios |
| Buscar ficheros `data/raw/<tabla>_*.json` en `subir_raw.py` | Subir todo el contenido de `data/raw/` | Se adapta al formato plano de `ingesta_itaca_bd.py` e ignora ficheros sueltos de prueba (como CSV) |

### Incidencias resueltas

| Problema | Causa | Solución |
| --- | --- | --- |
| No conectaba la base de datos | Estaba usando credenciales de un usuario que no existe, cree el usuario con permisos de solo lectura | Crear el usuario, se detalla en  [Crear usuario de solo lectura en Postgres](#crear-usuario-de-solo-lectura-en-postgres) |

## Resultado final

> Capturas del dashboard y del modelo, y enlace al vídeo o a la demo si la hay.
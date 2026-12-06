import glob, json, os, sys, boto3
from collections import defaultdict
from botocore.client import Config
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

BUCKET = "datalake"
TABLAS = ["alumnos", "contenidos", "calificaciones", "cursos"]

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9004",
    aws_access_key_id="admin",
    aws_secret_access_key=os.getenv("MINIO_PASSWORD"),
    config=Config(signature_version="s3v4"),
    region_name="us-east-1"
)


def existe(key: str) -> bool:
    try:
        s3.head_object(Bucket=BUCKET, Key=key)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "404":
            return False
        raise


def ultima_fecha(tabla: str) -> str:
    ficheros = sorted(glob.glob(f"data/raw/{tabla}_*.json"))
    if not ficheros:
        raise FileNotFoundError(f"No se encontró ningún JSON para {tabla} en data/raw/")
    return os.path.basename(ficheros[-1]).removeprefix(f"{tabla}_").removesuffix(".json")


def subir_tabla(fecha: str, tabla: str) -> None:
    with open(f"data/raw/{tabla}_{fecha}.json", encoding="utf-8") as f:
        registros = json.load(f)

    por_anyo = defaultdict(list)
    for r in registros:
        por_anyo[r["anyo"]].append(r)

    for anyo, filas in sorted(por_anyo.items()):
        key = f"raw/itaca/{tabla}/anyo={anyo}/{tabla}_{fecha}.json"
        if existe(key):
            print(f"Ya existe, no se sobrescribe: {key}")
            continue
        cuerpo = json.dumps(filas, ensure_ascii=False, indent=2).encode("utf-8")
        s3.put_object(Bucket=BUCKET, Key=key, Body=cuerpo)
        print(f"Subido: {key} ({len(filas)} registros)")

if __name__ == "__main__":
    fecha_arg = sys.argv[1] if len(sys.argv) > 1 else None
    for tabla in TABLAS:
        fecha = fecha_arg or ultima_fecha(tabla)
        subir_tabla(fecha, tabla)
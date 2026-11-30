"""Comprueba la práctica «La infraestructura de la plataforma de música».

Ejecútalo en tu ordenador, desde tu carpeta musica-streaming:
    python3 comprobar_compose.py        (en Windows: python comprobar_compose.py)

Puedes ejecutarlo tantas veces como quieras. Solo consulta: no arranca, para ni
borra nada.
"""
import json
import re
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path

ESPERADO = {"artistas": 400, "albumes": 882, "canciones": 5229}

aciertos = 0
total = 0


def comprobar(descripcion: str, ok: bool, pista: str = "") -> bool:
    global aciertos, total
    total += 1
    aciertos += bool(ok)
    print(f"  [{'OK' if ok else '  '}] {descripcion}")
    if not ok and pista:
        print(f"         Pista: {pista}")
    return bool(ok)


def ejecutar(*orden: str, timeout: int = 60) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(orden, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout)
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        return subprocess.CompletedProcess(orden, 1, "", str(error))


def instante(texto: str) -> datetime:
    """Convierte las fechas de Docker (con nanosegundos y Z) en datetime."""
    texto = re.sub(r"(\.\d{6})\d*", r"\1", texto.strip()).replace("Z", "+00:00")
    return datetime.fromisoformat(texto)


if not Path("cargar_canciones.py").is_file():
    raise SystemExit("\nEjecuta comprobar_compose.py desde tu carpeta musica-streaming, junto a cargar_canciones.py.")
if ejecutar("docker", "info").returncode != 0:
    raise SystemExit("\nNo puedo hablar con Docker. ¿Está Docker Desktop arrancado?")

# ------------------------------------------------------------------ Dockerfile
print("\nEl Dockerfile del cargador")
dockerfile = Path("Dockerfile").read_text(encoding="utf-8") if Path("Dockerfile").is_file() else ""
lineas = [l.strip() for l in dockerfile.splitlines() if l.strip() and not l.strip().startswith("#")]
comprobar("Hay un Dockerfile que parte de python:3.13-slim",
          any(re.match(r"FROM\s+python:3\.13-slim\b", l, re.I) for l in lineas),
          "crea un archivo Dockerfile (sin extensión) que empiece por FROM python:3.13-slim")
pos = {clave: next((i for i, l in enumerate(lineas) if re.search(patron, l, re.I)), None)
       for clave, patron in {"req": r"^COPY\s+.*requirements\.txt", "pip": r"^RUN\s+.*pip install",
                             "codigo": r"^COPY\s+.*(cargar_canciones\.py|\s\.\s)"}.items()}
comprobar("Instala las dependencias antes de copiar el código",
          None not in pos.values() and pos["req"] < pos["pip"] < pos["codigo"],
          "COPY requirements.txt, RUN pip install... y después COPY del código, en ese orden")
ignorados = Path(".dockerignore").read_text(encoding="utf-8") if Path(".dockerignore").is_file() else ""
comprobar("El .dockerignore deja fuera los datos y el .env",
          re.search(r"^/?datos/?\s*$", ignorados, re.M) and re.search(r"^/?\.env\s*$", ignorados, re.M),
          "crea .dockerignore (con el punto) con las líneas datos/ y .env")

# ------------------------------------------------------------------ compose.yaml
print("\nEl compose.yaml")
archivo = next((n for n in ("compose.yaml", "compose.yml", "docker-compose.yml", "docker-compose.yaml")
                if Path(n).is_file()), None)
config_proc = ejecutar("docker", "compose", "--profile", "*", "config", "--format", "json")   # con todos los perfiles
config = json.loads(config_proc.stdout) if config_proc.returncode == 0 else {}
error = (config_proc.stderr.strip().splitlines() or [""])[-1]
comprobar("Existe compose.yaml y docker compose config lo da por válido", archivo and config,
          f"docker compose config dice: {error}" if archivo else "crea el archivo compose.yaml en esta carpeta")
servicios = config.get("services", {})
comprobar("Declara los servicios db, adminer y cargador", {"db", "adminer", "cargador"} <= set(servicios),
          f"servicios encontrados: {', '.join(servicios) or 'ninguno'}")
db, adminer, cargador = (servicios.get(s, {}) for s in ("db", "adminer", "cargador"))

vol_db = next((v for v in db.get("volumes", []) if v.get("target") == "/var/lib/postgresql/data"), {})
comprobar("db usa postgres:17 y guarda sus datos en un volumen con nombre",
          db.get("image", "").startswith("postgres:17") and vol_db.get("type") == "volume",
          "image: postgres:17-alpine y un volumen como datos-pg:/var/lib/postgresql/data, "
          "declarado también en la sección volumes: del final")
comprobar("db tiene un healthcheck", bool(db.get("healthcheck", {}).get("test")),
          "añade healthcheck con test: pg_isready")
puerto_adminer = next((p.get("published") for p in adminer.get("ports", []) if p.get("target") == 8080), None)
comprobar("adminer publica su puerto 8080", puerto_adminer,
          'añade ports: - "8081:8080" (fuera:dentro)')
entorno = cargador.get("environment", {})
comprobar("cargador se construye con tu Dockerfile y se conecta a db por la red interna",
          "build" in cargador and entorno.get("PGHOST") == "db" and str(entorno.get("PGPORT", "5432")) == "5432",
          f"build: . y PGHOST: db, PGPORT: 5432 (tienes PGHOST={entorno.get('PGHOST')}, "
          f"PGPORT={entorno.get('PGPORT')}). Dentro de la red no se usa localhost ni el puerto publicado")
comprobar("cargador espera a que db esté sana",
          cargador.get("depends_on", {}).get("db", {}).get("condition") == "service_healthy",
          "depends_on: db: condition: service_healthy")
datos = next((v for v in cargador.get("volumes", []) if v.get("target") == "/app/datos"), {})
comprobar("cargador monta la carpeta datos en /app/datos en solo lectura",
          datos.get("type") == "bind" and datos.get("read_only"),
          "volumes: - ./datos:/app/datos:ro")
texto = Path(archivo).read_text(encoding="utf-8") if archivo else ""
clave = db.get("environment", {}).get("POSTGRES_PASSWORD", "")
comprobar("La contraseña viene del .env: no está escrita en compose.yaml ni es la del ejemplo",
          clave and clave not in texto and clave != "cambia-esta-clave",
          "cópiala a .env, cámbiala allí y usa env_file: .env o ${POSTGRES_PASSWORD} en compose.yaml")

# ------------------------------------------------------------------ Git
print("\nGit")
raiz = ejecutar("git", "rev-parse", "--show-toplevel").stdout.strip()
es_repo = bool(raiz) and Path(raiz).resolve() == Path.cwd().resolve()
seguidos = set(ejecutar("git", "ls-files").stdout.split()) if es_repo else set()
comprobar("musica-streaming es un repositorio con al menos un commit",
          es_repo and ejecutar("git", "rev-parse", "--verify", "-q", "HEAD").returncode == 0,
          "git init, y haz un commit" if not raiz or es_repo else
          f"estás dentro de otro repositorio ({raiz}): mueve la carpeta a ~/proyectos/master")
ignorado = es_repo and ejecutar("git", "check-ignore", "-q", ".env").returncode == 0
faltan = [f for f in (archivo or "compose.yaml", "Dockerfile", ".env.ejemplo", ".gitignore") if f not in seguidos]
comprobar("El .env está ignorado y el resto de archivos del proyecto, guardados",
          es_repo and ignorado and ".env" not in seguidos and not faltan,
          ".env debe estar en el .gitignore y no en el repositorio" if not ignorado or ".env" in seguidos
          else f"falta guardar: {', '.join(faltan)}")

# ------------------------------------------------------------------ en marcha
print("\nEn marcha")
estado = {}
for linea in ejecutar("docker", "compose", "ps", "-a", "--format", "json").stdout.splitlines():
    try:
        c = json.loads(linea)
        estado[c["Service"]] = c
    except (json.JSONDecodeError, KeyError):
        pass
comprobar("db está en marcha y sana",
          estado.get("db", {}).get("State") == "running" and estado.get("db", {}).get("Health") == "healthy",
          "docker compose up -d, y espera a que docker compose ps diga (healthy)")
perfiles = adminer.get("profiles")
responde = False
if puerto_adminer:
    try:
        responde = urllib.request.urlopen(f"http://localhost:{puerto_adminer}/", timeout=5).status == 200
    except OSError:
        pass
comprobar("Adminer responde en el navegador", responde or (perfiles and "adminer" not in estado),
          f"abre http://localhost:{puerto_adminer or 8081}. ¿Está en marcha? (docker compose ps)")
car = estado.get("cargador", {})
pista = "mira qué pasó con docker compose logs cargador" if car else "aún no se ha ejecutado: docker compose up -d"
if car and "password authentication failed" in ejecutar("docker", "compose", "logs", "cargador").stdout:
    pista = ("la contraseña no coincide. Postgres solo lee POSTGRES_PASSWORD la primera vez, al crear el volumen: "
             "si la cambiaste después, vuelve a ponerla como estaba o empieza de cero con docker compose down -v")
comprobar("El cargador terminó sin errores", car.get("State") == "exited" and car.get("ExitCode") == 0, pista)
filas = {}
if estado.get("db", {}).get("State") == "running":
    usuario = db.get("environment", {}).get("POSTGRES_USER", "postgres")
    base = db.get("environment", {}).get("POSTGRES_DB", usuario)
    for tabla in ESPERADO:
        r = ejecutar("docker", "compose", "exec", "-T", "db", "psql", "-U", usuario, "-d", base,
                     "-tAc", f"SELECT count(*) FROM {tabla}")
        filas[tabla] = int(r.stdout.strip()) if r.stdout.strip().isdigit() else None
comprobar(f"La base de datos tiene {ESPERADO['artistas']} artistas, {ESPERADO['albumes']} álbumes "
          f"y {ESPERADO['canciones']} canciones", filas == ESPERADO,
          f"hay {filas}" if filas else "la base de datos no está en marcha o el cargador no ha creado las tablas")
sobrevive = False
nombre_vol = config.get("volumes", {}).get(vol_db.get("source", ""), {}).get("name")
id_db = estado.get("db", {}).get("ID")
if nombre_vol and id_db and filas == ESPERADO:
    creado_vol = ejecutar("docker", "volume", "inspect", nombre_vol, "--format", "{{.CreatedAt}}").stdout
    creado_db = ejecutar("docker", "inspect", id_db, "--format", "{{.Created}}").stdout
    try:
        sobrevive = (instante(creado_db) - instante(creado_vol)).total_seconds() > 5
    except ValueError:
        pass
comprobar("Los datos han sobrevivido a borrar y crear de nuevo el contenedor de db", sobrevive,
          "haz docker compose down (sin -v) y docker compose up -d: las canciones deben seguir ahí")

# ------------------------------------------------------------------ retos extra
if perfiles:
    print(f"  [++] Reto extra: Adminer solo arranca con el perfil {', '.join(perfiles)}")
copias = [p for p in Path(".").glob("*.sql") if "CREATE TABLE public.canciones" in p.read_text(encoding="utf-8", errors="ignore")]
if copias:
    print(f"  [++] Reto extra: tienes una copia de seguridad ({copias[0].name})")

print(f"\n{aciertos} de {total} comprobaciones correctas.")
if aciertos == total:
    print("La infraestructura de la plataforma está lista.")

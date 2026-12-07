import json
import sqlite3
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DATOS = Path(__file__).resolve().parent / "datos"


class ErrorAPI(Exception):
    def __init__(self, codigo, mensaje):
        self.codigo = codigo
        super().__init__(mensaje)


@contextmanager
def base(nombre):
    # Cada servicio abre únicamente su propio archivo SQLite.
    DATOS.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DATOS / f"{nombre}.sqlite3")) as conexion:
        conexion.row_factory = sqlite3.Row
        with conexion:
            yield conexion


def texto(datos, campo):
    valor = datos.get(campo)
    if not isinstance(valor, str) or not valor.strip() or len(valor.strip()) > 150:
        raise ErrorAPI(400, f"Revisa el campo {campo} (1 a 150 caracteres).")
    return valor.strip()


def entero(datos, campo):
    valor = datos.get(campo)
    if type(valor) is not int or not 1 <= valor <= 2**63 - 1:
        raise ErrorAPI(400, f"El campo {campo} debe ser un entero positivo.")
    return valor


def llamar(puerto, ruta, datos=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    peticion = Request(f"http://127.0.0.1:{puerto}{ruta}", data=cuerpo,
                       headers={"Content-Type": "application/json"})
    try:
        with urlopen(peticion, timeout=4) as respuesta:
            return respuesta.status, json.load(respuesta)
    except HTTPError as error:
        with error:
            raise ErrorAPI(error.code, json.load(error)["error"]) from error
    except (URLError, TimeoutError) as error:
        raise ErrorAPI(503, "Servicio temporalmente inaccesible. Intenta de nuevo.") from error


def servir(puerto, operaciones, archivos=None):
    archivos = archivos or {}

    class Controlador(BaseHTTPRequestHandler):
        def do_GET(self):
            self.procesar()

        def do_POST(self):
            self.procesar()

        def responder(self, codigo, contenido, tipo):
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(contenido)))
            self.end_headers()
            self.wfile.write(contenido)

        def procesar(self):
            try:
                if self.command == "GET" and self.path in archivos:
                    archivo, tipo = archivos[self.path]
                    self.responder(200, archivo.read_bytes(), tipo)
                    return
                operacion = operaciones.get((self.command, self.path))
                if operacion is None:
                    raise ErrorAPI(404, "Ruta desconocida.")
                datos = {}
                if self.command == "POST":
                    longitud = int(self.headers.get("Content-Length", 0))
                    if not 0 < longitud <= 8192:
                        raise ErrorAPI(400, "Envía un objeto JSON de hasta 8 KB.")
                    datos = json.loads(self.rfile.read(longitud))
                    if not isinstance(datos, dict):
                        raise ErrorAPI(400, "Se esperaba un objeto JSON.")
                codigo, resultado = operacion(datos)
            except ErrorAPI as error:
                codigo, resultado = error.codigo, {"error": str(error)}
            except (ValueError, UnicodeError):
                codigo, resultado = 400, {"error": "Solicitud JSON inválida."}
            except sqlite3.OperationalError:
                codigo, resultado = 503, {"error": "Base de datos temporalmente inaccesible."}
            self.responder(codigo, json.dumps(resultado, ensure_ascii=False).encode(),
                           "application/json; charset=utf-8")

    with ThreadingHTTPServer(("127.0.0.1", puerto), Controlador) as servidor:
        print(f"Escuchando en http://127.0.0.1:{puerto}", flush=True)
        servidor.serve_forever()

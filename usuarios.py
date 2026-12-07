import sqlite3
from comun import ErrorAPI, base, entero, servir, texto


def registrar(datos):
    nombre = texto(datos, "nombre")
    correo = texto(datos, "correo").lower()
    local, _, dominio = correo.partition("@")
    if not local or "." not in dominio or correo.count("@") != 1 or any(c.isspace() for c in correo):
        raise ErrorAPI(400, "Escribe un correo válido.")
    try:
        with base("usuarios") as db:
            cursor = db.execute("INSERT INTO usuarios (nombre, correo) VALUES (?, ?)", (nombre, correo))
            return 201, {"id": cursor.lastrowid, "nombre": nombre, "correo": correo}
    except sqlite3.IntegrityError as error:
        raise ErrorAPI(409, "El correo ya está registrado.") from error


def listar(_):
    with base("usuarios") as db:
        return 200, [dict(fila) for fila in db.execute("SELECT * FROM usuarios ORDER BY id")]


def verificar(datos):
    # Préstamos consulta esta API para comprobar la existencia del usuario.
    with base("usuarios") as db:
        fila = db.execute("SELECT id FROM usuarios WHERE id = ?", (entero(datos, "usuario_id"),)).fetchone()
        if fila is None:
            raise ErrorAPI(404, "El usuario no existe.")
        return 200, dict(fila)


if __name__ == "__main__":
    with base("usuarios") as db:
        db.execute("""CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, correo TEXT NOT NULL UNIQUE
        )""")
    servir(8001, {("GET", "/usuarios"): listar, ("POST", "/usuarios"): registrar,
                  ("POST", "/usuarios/verificar"): verificar})

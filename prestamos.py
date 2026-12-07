from uuid import UUID
from comun import ErrorAPI, base, entero, llamar, servir, texto


def registrar(datos):
    usuario_id = entero(datos, "usuario_id")
    libro_id = entero(datos, "libro_id")
    solicitud_id = str(UUID(texto(datos, "solicitud_id")))

    llamar(8001, "/usuarios/verificar", {"usuario_id": usuario_id})

    # Conserva el par de IDs antes de llamar a Libros para poder reintentar la misma solicitud.
    with base("prestamos") as db:
        db.execute("""INSERT INTO prestamos (solicitud_id, usuario_id, libro_id)
                      VALUES (?, ?, ?) ON CONFLICT(solicitud_id) DO NOTHING""",
                   (solicitud_id, usuario_id, libro_id))
        fila = db.execute("SELECT * FROM prestamos WHERE solicitud_id = ?", (solicitud_id,)).fetchone()
        if (fila["usuario_id"], fila["libro_id"]) != (usuario_id, libro_id):
            raise ErrorAPI(409, "La solicitud corresponde a otros datos.")

    if fila["fecha"] is not None:
        return 200, publico(fila)

    llamar(8002, "/libros/reservar", {"libro_id": libro_id, "solicitud_id": solicitud_id})
    with base("prestamos") as db:
        # El préstamo se confirma y entra al historial solo tras las dos validaciones.
        db.execute("UPDATE prestamos SET fecha = CURRENT_TIMESTAMP WHERE id = ? AND fecha IS NULL",
                   (fila["id"],))
        confirmado = db.execute("SELECT * FROM prestamos WHERE id = ?", (fila["id"],)).fetchone()
        return 201, publico(confirmado)


def publico(fila):
    return {campo: fila[campo] for campo in ("id", "usuario_id", "libro_id", "fecha")}


def historial(_):
    with base("prestamos") as db:
        return 200, [publico(fila) for fila in db.execute(
            "SELECT * FROM prestamos WHERE fecha IS NOT NULL ORDER BY fecha DESC, id DESC"
        )]


if __name__ == "__main__":
    with base("prestamos") as db:
        db.execute("""CREATE TABLE IF NOT EXISTS prestamos (
            id INTEGER PRIMARY KEY, solicitud_id TEXT NOT NULL UNIQUE,
            usuario_id INTEGER NOT NULL, libro_id INTEGER NOT NULL, fecha TEXT
        )""")
    servir(8003, {("GET", "/prestamos"): historial, ("POST", "/prestamos"): registrar})

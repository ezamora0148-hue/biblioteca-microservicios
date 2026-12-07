from comun import ErrorAPI, base, entero, servir, texto


def registrar(datos):
    titulo = texto(datos, "titulo")
    autor = texto(datos, "autor")
    with base("libros") as db:
        cursor = db.execute("INSERT INTO libros (titulo, autor) VALUES (?, ?)", (titulo, autor))
        return 201, {"id": cursor.lastrowid, "titulo": titulo, "autor": autor}


def disponibles(_):
    with base("libros") as db:
        filas = db.execute("SELECT id, titulo, autor FROM libros WHERE reserva IS NULL ORDER BY id")
        return 200, [dict(fila) for fila in filas]


def reservar(datos):
    libro_id = entero(datos, "libro_id")
    solicitud_id = texto(datos, "solicitud_id")
    with base("libros") as db:
        # La escritura condicional impide que dos solicitudes ocupen el mismo ejemplar.
        cursor = db.execute("""UPDATE libros SET reserva = ?
                               WHERE id = ? AND (reserva IS NULL OR reserva = ?)""",
                            (solicitud_id, libro_id, solicitud_id))
        if cursor.rowcount:
            return 200, {"libro_id": libro_id}
        if db.execute("SELECT 1 FROM libros WHERE id = ?", (libro_id,)).fetchone() is None:
            raise ErrorAPI(404, "El libro no existe.")
        raise ErrorAPI(409, "El libro ya no está disponible.")


if __name__ == "__main__":
    with base("libros") as db:
        db.execute("""CREATE TABLE IF NOT EXISTS libros (
            id INTEGER PRIMARY KEY, titulo TEXT NOT NULL, autor TEXT NOT NULL, reserva TEXT
        )""")
    servir(8002, {("GET", "/libros/disponibles"): disponibles, ("POST", "/libros"): registrar,
                  ("POST", "/libros/reservar"): reservar})

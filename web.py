from pathlib import Path
from comun import llamar, servir

WEB = Path(__file__).resolve().parent / "web"


def proxy(puerto, ruta, metodo):
    # Reenvía las solicitudes del navegador a la API correspondiente.
    def reenviar(datos):
        return llamar(puerto, ruta, datos if metodo == "POST" else None)
    return reenviar


if __name__ == "__main__":
    rutas = [
        ("GET", "/usuarios", 8001), ("POST", "/usuarios", 8001),
        ("GET", "/libros/disponibles", 8002), ("POST", "/libros", 8002),
        ("GET", "/prestamos", 8003), ("POST", "/prestamos", 8003),
    ]
    servir(8000, {(metodo, "/api" + ruta): proxy(puerto, ruta, metodo)
                  for metodo, ruta, puerto in rutas}, {
        "/": (WEB / "index.html", "text/html; charset=utf-8"),
        "/app.js": (WEB / "app.js", "text/javascript; charset=utf-8"),
        "/estilos.css": (WEB / "estilos.css", "text/css; charset=utf-8"),
    })

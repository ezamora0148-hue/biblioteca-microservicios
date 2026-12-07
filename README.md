# Biblioteca con microservicios

Actividad #6 · Unidad 3

La aplicación permite registrar usuarios y libros, consultar ejemplares disponibles y ver el historial de préstamos. Cada servicio usa su propia base SQLite. Antes de confirmar un préstamo, Préstamos verifica que el usuario exista y que el ejemplar esté disponible.

## Cómo abrir la aplicación

1. Abre la carpeta del proyecto en Visual Studio Code. Necesitas Python 3.10 o superior.
2. Ve a **Terminal → Nueva terminal**. Abre cuatro terminales con el botón **+** y ejecuta un comando en cada una.

   | Terminal | Comando |
   | --- | --- |
   | 1 | `python usuarios.py` |
   | 2 | `python libros.py` |
   | 3 | `python prestamos.py` |
   | 4 | `python web.py` |

   Si tu equipo usa `py` o `python3`, reemplaza `python` en los cuatro comandos.
3. Deja las terminales abiertas y entra en [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Cómo probar un préstamo

1. Registra a Ana Pérez con `ana@example.com` y agrega un libro. Anota los dos IDs que aparecen en pantalla.
2. Intenta prestar el libro al usuario `999999`. La aplicación debe indicar que el usuario no existe.
3. Registra el préstamo con los IDs de Ana y del libro. Debe aparecer en el historial.
4. Intenta prestar el mismo ejemplar otra vez. La aplicación debe indicar que el libro ya no está disponible.

## Aportes y repositorio

| Integrante | Parte que desarrolló |
| --- | --- |
| [Nombre] | [Aporte realizado] |

Agrega una fila por integrante.

**Repositorio compartido del grupo** · [Pegar aquí el enlace real]

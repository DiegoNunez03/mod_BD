from tempfile import TemporaryDirectory
from pathlib import Path
import sqlite3

from modulo_base_datos import (
    inicializar_base_datos,
    GestorMigraciones
)

with TemporaryDirectory() as carpeta:

    bd = inicializar_base_datos(Path(carpeta) / "prueba.db")
    gestor = GestorMigraciones(bd)

    sentencias = [
        "CREATE TABLE prueba (id INTEGER PRIMARY KEY, titulo TEXT)"
    ]

    print(gestor.aplicar("prueba", 1, sentencias))
    print(gestor.aplicar("prueba", 1, sentencias))

    sentencias_v2 = [
        "ALTER TABLE prueba ADD COLUMN descripcion TEXT"
    ]

    try:
        gestor.aplicar("prueba", 3, sentencias_v2)

    except ValueError as error:
        print(error)

    print(gestor.aplicar("prueba", 2, sentencias_v2))

    with bd.transaccion() as conexion:
        registros = conexion.execute(
            "SELECT modulo, version FROM migraciones"
        ).fetchall()

        print(registros)


# import sqlite3

    try:
        gestor.aplicar(
            "prueba",
            3,
            [
                "ALTER TABLE prueba ADD COLUMN prueba_error TEXT",
                "SENTENCIA INVALIDA"
            ]
        )

    except sqlite3.OperationalError:
        print("Migración revertida.")

    with bd.transaccion() as conexion:

        columnas = conexion.execute(
            "PRAGMA table_info(prueba)"
        ).fetchall()

        print([columna[1] for columna in columnas])

        versiones = conexion.execute(
            "SELECT version FROM migraciones ORDER BY version"
        ).fetchall()

        print(versiones) 
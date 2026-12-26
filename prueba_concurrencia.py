from tempfile import TemporaryDirectory
from pathlib import Path
from modulo_base_datos import inicializar_base_datos

with TemporaryDirectory() as carpeta:

    bd = inicializar_base_datos(Path(carpeta) / "prueba.db")

    with bd.transaccion() as conexion:
        conexion.execute("CREATE TABLE prueba (titulo TEXT)")
        conexion.execute("INSERT INTO prueba VALUES ('Confirmado')")

    lector = bd.conectar()

    try:
        with bd.transaccion() as escritor:
            escritor.execute("INSERT INTO prueba VALUES ('Nuevo')")

            print("Durante la escritura:")
            print(lector.execute("SELECT * FROM prueba").fetchall())

        print("Después del commit:")
        print(lector.execute("SELECT * FROM prueba").fetchall())

    finally:
        lector.close()
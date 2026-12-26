from tempfile import TemporaryDirectory
from pathlib import Path
from modulo_base_datos import inicializar_base_datos

with TemporaryDirectory() as carpeta:

    bd = inicializar_base_datos(Path(carpeta) / "prueba.db")

    with bd.transaccion() as conexion:
        conexion.execute("CREATE TABLE prueba (titulo TEXT)")
        conexion.execute("INSERT INTO prueba VALUES ('Confirmado')")

    try:
        with bd.transaccion() as conexion:
            conexion.execute("INSERT INTO prueba VALUES ('Pendiente')")
            raise RuntimeError("Error simulado")

    except RuntimeError:
        print("Rollback realizado.")

    with bd.transaccion() as conexion:
        registros = conexion.execute("SELECT * FROM prueba").fetchall()
        print(registros)
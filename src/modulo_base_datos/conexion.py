import sqlite3
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Generator


class ConexionSQLite:

    def __init__(self, ruta: str | Path, timeout: float = 5.0):
        self.ruta = Path(ruta).resolve()
        self.timeout = timeout

    def conectar(self) -> sqlite3.Connection:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        conexion = sqlite3.connect(self.ruta,timeout=self.timeout)
        conexion.execute("PRAGMA foreign_keys = ON")
        return conexion

    @contextmanager
    def transaccion(self) -> Generator[sqlite3.Connection, None, None]:
        conexion = self.conectar()
        try:
            conexion.execute("BEGIN")
            yield conexion
            conexion.commit()

        except BaseException:
            conexion.rollback()
            raise

        finally:
            conexion.close()

def inicializar_base_datos(ruta: str | Path, timeout: float = 5.0) -> ConexionSQLite:
    bd = ConexionSQLite(ruta, timeout)
    conexion = bd.conectar()

    try:
        resultado = conexion.execute(
            "PRAGMA journal_mode = WAL"
        ).fetchone()

        if resultado[0].lower() != "wal":
            raise RuntimeError("No se pudo activar WAL.")

    finally:
        conexion.close()

    return bd
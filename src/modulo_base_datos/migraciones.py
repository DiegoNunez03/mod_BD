from .conexion import ConexionSQLite


class GestorMigraciones:

    def __init__(self, bd: ConexionSQLite):
        self.bd = bd

    def aplicar(self, modulo: str, version: int, sentencias: list[str]) -> bool:

        with self.bd.transaccion() as conexion:

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS migraciones (
                    modulo TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    fecha_aplicacion TEXT DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (modulo, version)
                )
            """)

            existente = conexion.execute(
                """SELECT 1 FROM migraciones
                   WHERE modulo = ? AND version = ?""",
                (modulo, version)
            ).fetchone()

            if existente is not None:
                return False

            ultima_version = conexion.execute(
                """SELECT COALESCE(MAX(version), 0)
                FROM migraciones
                WHERE modulo = ?""",
                (modulo,)
            ).fetchone()[0]

            if version != ultima_version + 1:
                raise ValueError(
                    f"Se esperaba la versión {ultima_version + 1}, "
                    f"pero se recibió la versión {version}."
                )
            
            for sentencia in sentencias:
                conexion.execute(sentencia)

            conexion.execute(
                """INSERT INTO migraciones (modulo, version)
                   VALUES (?, ?)""",
                (modulo, version)
            )

            return True
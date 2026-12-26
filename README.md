# NEXO — Módulo Base de Datos

Componente transversal de NEXO para la administración del almacenamiento mediante SQLite. Está diseñado como un paquete Python independiente, reutilizable por los adaptadores de persistencia de los demás módulos.

## Funcionalidades

- Inicialización de una base de datos SQLite en una ruta proporcionada por la aplicación.
- Apertura y cierre de conexiones.
- Activación de claves foráneas.
- Gestión de transacciones con confirmación (`commit`) y reversión (`rollback`) automáticas.
- Configuración de concurrencia mediante WAL y tiempo de espera configurable.
- Gestión de migraciones estructurales versionadas e independientes por módulo.
- Prevención de migraciones duplicadas o fuera de secuencia.
- Reversión de migraciones fallidas.

## Requisitos

- Python 3.12 o superior.
- No requiere dependencias externas en tiempo de ejecución: SQLite forma parte de la biblioteca estándar de Python.

## Estructura del proyecto

```text
modulo_base_datos/
├── pyproject.toml
├── README.md
├── src/
│   └── modulo_base_datos/
│       ├── __init__.py
│       ├── conexion.py
│       └── migraciones.py
├── prueba_transaccion.py
├── prueba_concurrencia.py
└── prueba_migraciones.py
```

## Construcción del paquete

Desde la raíz del proyecto, en Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install build

python -m build --sdist
```

El comando de construcción genera una distribución de código fuente (`.tar.gz`) en la carpeta `dist/`. Su nombre incluye la versión declarada en `pyproject.toml`.

Para comprobar la distribución generada:

```bash
ls dist/
```

## Instalación en otro módulo

Desde el entorno virtual del módulo consumidor, instalar el paquete generado. Por ejemplo, si ambos proyectos se encuentran al mismo nivel y se construyó la versión 0.2.0:

```bash
python -m pip install ../modulo_base_datos/dist/modulo_base_datos-0.2.0.tar.gz
```

Para actualizar una instalación existente, utilizar el archivo de la nueva versión con `--upgrade`.

Reemplazar el número de versión del ejemplo por el de la distribución que corresponda.

Verificar la instalación:

```bash
python -m pip show modulo-base-datos
python -c "from modulo_base_datos import ConexionSQLite; print(ConexionSQLite)"
```

## Interfaz pública

```python
from modulo_base_datos import (
    ConexionSQLite,
    inicializar_base_datos,
    GestorMigraciones,
)
```

### Inicialización de la base de datos

```python
from pathlib import Path
from modulo_base_datos import inicializar_base_datos

ruta = Path("data/nexo.db")
bd = inicializar_base_datos(ruta, timeout=5.0)
```

La aplicación principal es responsable de suministrar la ruta de la base de datos compartida. Se utiliza una ruta relativa a modo de ejemplo.

### Ejecución de transacciones y migraciones

```python
from modulo_base_datos import GestorMigraciones

gestor = GestorMigraciones(bd)

gestor.aplicar(
    "ejemplo",
    1,
    [
        "CREATE TABLE ejemplo (id INTEGER PRIMARY KEY, titulo TEXT NOT NULL)"
    ]
)

with bd.transaccion() as conexion:
    conexion.execute(
        "INSERT INTO ejemplo (titulo) VALUES (?)",
        ("Registro de ejemplo",)
    )
```

La migración mostrada es ilustrativa y no forma parte del esquema funcional de NEXO. El gestor devuelve `True` si la migración se aplicó y `False` si ya estaba registrada. Ante un error, la transacción se revierte y la excepción se propaga.

## Pruebas de desarrollo

Desde la raíz del proyecto:

```bash
PYTHONPATH=src python prueba_transaccion.py
PYTHONPATH=src python prueba_concurrencia.py
PYTHONPATH=src python prueba_migraciones.py
```

Las pruebas utilizan bases de datos temporales para no modificar los datos de NEXO. Verifican la confirmación y reversión de transacciones, la coexistencia de lecturas y escrituras, y la aplicación ordenada, única y atómica de las migraciones.

## Alcance y consideraciones

- El módulo no define los esquemas funcionales de Biblioteca, Proyectos u otros módulos. Cada módulo es responsable de sus tablas y migraciones.
- Las migraciones se ejecutan de forma secuencial durante la inicialización, antes de comenzar las operaciones concurrentes. Sus sentencias deben proceder del código de los módulos, no de entradas arbitrarias del usuario, y no deben gestionar transacciones por su cuenta.
- SQLite admite una sola transacción de escritura simultánea, incluso con WAL activado.
- Los adaptadores de persistencia de cada módulo son responsables de implementar las operaciones CRUD y las reglas correspondientes.
- La importación de los datos históricos desde JSON a SQLite queda fuera del alcance de este paquete.

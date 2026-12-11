
from pathlib import Path
import sqlite3

# Ruta de la base de datos local de PIASAP
BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BASE_DIR / "data" / "piasap.db"


def obtener_conexion():
    """Abre una conexión con SQLite."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(DATABASE_PATH)
    conexion.row_factory = sqlite3.Row

    return conexion


def inicializar_base_datos():
    """Crea la tabla de auditorías si todavía no existe."""
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS audits (
                id TEXT PRIMARY KEY,
                project_name TEXT NOT NULL,
                target TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conexion.commit()

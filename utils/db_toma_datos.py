"""Módulo para gestionar la base de datos SQLite de toma de datos."""
import sqlite3
import os
import pandas as pd
from datetime import date

# Ruta de la base de datos (en data/ para mantener estructura del proyecto)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "toma_datos.db")


def _get_connection():
    """Obtiene conexión a la base de datos, creando el directorio si no existe."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Crea la tabla toma_datos si no existe."""
    conn = _get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS toma_datos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            lote TEXT NOT NULL,
            operario TEXT NOT NULL,
            sala INTEGER NOT NULL,
            n_cajas INTEGER NOT NULL,
            peso_bruto REAL NOT NULL,
            peso_neto_larva REAL NOT NULL,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def insertar_registro(fecha: date, lote: str, operario: str, sala: int,
                     n_cajas: int, peso_bruto: float, peso_neto_larva: float) -> bool:
    """Inserta un nuevo registro en la tabla toma_datos."""
    try:
        conn = _get_connection()
        conn.execute(
            """INSERT INTO toma_datos 
               (fecha, lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (str(fecha), lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva)
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def obtener_todos() -> pd.DataFrame:
    """Devuelve todos los registros como DataFrame para consultas y visualización."""
    conn = _get_connection()
    df = pd.read_sql_query(
        "SELECT id, fecha, lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva, creado_en FROM toma_datos ORDER BY creado_en DESC",
        conn
    )
    conn.close()
    return df


def ejecutar_sql(query: str) -> pd.DataFrame:
    """
    Ejecuta una consulta SQL SELECT y devuelve el resultado como DataFrame.
    Solo permite SELECT por seguridad.
    """
    query_upper = query.strip().upper()
    if not query_upper.startswith("SELECT"):
        raise ValueError("Solo se permiten consultas SELECT.")
    conn = _get_connection()
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

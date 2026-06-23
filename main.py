"""
IPC Salud — API de Pacientes
Backend: FastAPI + MySQL
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="IPC Salud API", version="1.0.0")

# ── CORS: permite que el HTML pueda llamar a la API ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # En producción: pon el dominio exacto de tu sistema
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ── Conexión a MySQL ──
def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ipc_salud"),
    )


# ── ENDPOINT: buscar paciente por DNI ──
@app.get("/paciente/{dni}")
def buscar_paciente(dni: str):
    """
    Busca un paciente por DNI.
    Devuelve sus datos para autocompletar el formulario de citas.
    """
    if not dni.strip():
        raise HTTPException(status_code=400, detail="DNI vacío")

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                DNI                  AS dni,
                `APELLIDOS Y NOMBRES` AS apellidos_nombres,
                CELULAR              AS celular,
                CORREO               AS correo,
                SEGURO               AS seguro,
                SEXO                 AS sexo,
                `FECHA DE NAC.`      AS fecha_nac,
                EDAD                 AS edad,
                ATENCION             AS atencion
            FROM pacientes
            WHERE DNI = %s
            LIMIT 1
            """,
            (dni.strip(),)
        )

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail="Paciente no encontrado")

        return row

    except HTTPException:
        raise
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Error de base de datos: {str(e)}")


# ── ENDPOINT: health check ──
@app.get("/health")
def health():
    return {"status": "ok", "sistema": "IPC Salud API"}

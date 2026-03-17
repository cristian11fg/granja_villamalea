import streamlit as st
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.db_toma_datos import init_db, obtener_todos, ejecutar_sql

st.set_page_config(page_title="Tabla Maestra - Protiberia", layout="wide")

# Contraseña requerida para acceder (en producción considerar st.secrets o variables de entorno)
PASSWORD_CORRECTA = "Villainsect22"

# Inicializar estado de sesión para la autenticación
if "tabla_maestra_autorizado" not in st.session_state:
    st.session_state.tabla_maestra_autorizado = False

st.markdown("<h1 style='color: #2e7d32;'>🗄️ TABLA MAESTRA</h1>", unsafe_allow_html=True)

if st.sidebar.button("🏠 Volver al Inicio"):
    st.session_state.tabla_maestra_autorizado = False  # Cerrar sesión al salir
    st.switch_page("app.py")

# --- COMPROBACIÓN DE CONTRASEÑA ---
if not st.session_state.tabla_maestra_autorizado:
    st.warning("🔒 Esta vista está protegida. Introduce la contraseña para acceder.")
    pwd = st.text_input("Contraseña", type="password", placeholder="Introduce la contraseña")
    if st.button("Acceder"):
        if pwd == PASSWORD_CORRECTA:
            st.session_state.tabla_maestra_autorizado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")
    st.stop()

# Usuario autorizado: mostrar opción de cerrar sesión
if st.sidebar.button("🔓 Cerrar sesión"):
    st.session_state.tabla_maestra_autorizado = False
    st.rerun()

# --- CONTENIDO: TABLA MAESTRA ---
init_db()
df = obtener_todos()

if df.empty:
    st.info("No hay registros en la tabla maestra. Los datos se añaden desde **TOMA DE DATOS**.")
else:
    tipo_registro = st.radio(
        "Tipo de registro",
        options=["Todos", "Solo históricos", "Solo reales"],
        horizontal=True,
    )

    if tipo_registro == "Solo históricos":
        df = df[df["operario"] == "Carga Historica"].copy()
    elif tipo_registro == "Solo reales":
        df = df[df["operario"] != "Carga Historica"].copy()

    st.subheader("📋 Registros de Toma de Datos")
    st.dataframe(df, use_container_width=True)

    # --- CONSULTAS SQL PERSONALIZADAS ---
    st.divider()
    st.subheader("🔍 Consultas SQL")
    st.caption("Escribe consultas SELECT sobre la tabla `toma_datos`. Columnas: id, fecha, lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva, creado_en")

    sql = st.text_area(
        "Consulta SQL",
        value="SELECT * FROM toma_datos ORDER BY fecha DESC LIMIT 100",
        height=100
    )
    if st.button("Ejecutar consulta"):
        try:
            resultado = ejecutar_sql(sql)
            st.dataframe(resultado, use_container_width=True)
            st.success(f"✅ {len(resultado)} filas devueltas.")
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Error en la consulta: {e}")

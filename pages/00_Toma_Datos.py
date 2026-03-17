import streamlit as st
import os
import sys
from datetime import date

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.db_toma_datos import init_db, insertar_registro

st.set_page_config(page_title="Toma de Datos - Protiberia", layout="wide")

init_db()

# Estilo consistente con el resto de la app
st.markdown("<h1 style='color: #2e7d32;'>📋 TOMA DE DATOS</h1>", unsafe_allow_html=True)
st.markdown("Registro de pesadas y datos de producción.")

if st.sidebar.button("🏠 Volver al Inicio"):
    st.switch_page("app.py")

# --- FORMULARIO ---
with st.form("form_toma_datos", clear_on_submit=True):
    st.subheader("Datos de la toma")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fecha = st.date_input(
            "Fecha",
            value=date.today(),
            help="Fecha de la toma de datos"
        )
        
        lotes = [f"H-{i}" for i in range(1, 53)]  # H-1 a H-52
        lote = st.selectbox(
            "Lote",
            options=lotes,
            help="Seleccione el lote (H-1 a H-52)"
        )
        
        operarios = ["Ruth Cordoba", "Laura Eced", "Saul Cervera"]
        operario = st.selectbox(
            "Operario",
            options=operarios,
            help="Operario responsable de la toma"
        )
        
        sala = st.selectbox(
            "Sala",
            options=[1, 2, 3, 4, 5, 6],
            help="Número de sala"
        )
    
    with col2:
        n_cajas = st.number_input(
            "Nº de cajas",
            min_value=1,
            value=1,
            step=1,
            help="Número de cajas"
        )
        
        peso_bruto = st.number_input(
            "Peso Bruto (kg)",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.2f",
            help="Peso total: Larva + frass"
        )
        
        peso_neto_larva = st.number_input(
            "Peso neto larva (kg)",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.2f",
            help="Peso neto de larva"
        )
    
    submitted = st.form_submit_button("Guardar registro")
    
    if submitted:
        # Validaciones básicas
        if peso_bruto <= 0 and peso_neto_larva <= 0:
            st.error("Debe introducir al menos un peso (bruto o neto).")
        else:
            ok = insertar_registro(fecha, lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva)
            if ok:
                st.success(
                    f"✅ **Registro guardado en la base de datos**\n\n"
                    f"- Fecha: {fecha}\n"
                    f"- Lote: {lote}\n"
                    f"- Operario: {operario}\n"
                    f"- Sala: {sala}\n"
                    f"- Cajas: {n_cajas}\n"
                    f"- Peso Bruto: {peso_bruto:.2f} kg\n"
                    f"- Peso Neto Larva: {peso_neto_larva:.2f} kg"
                )
            else:
                st.error("Error al guardar el registro. Inténtelo de nuevo.")

import streamlit as st
import os

st.set_page_config(page_title="PROTIBERIA - Control de Producción", layout="wide", initial_sidebar_state="collapsed")

# --- CSS PERSONALIZADO (ADDIÓS BOTONES FEOS) ---
st.markdown("""
    <style>
    /* Fondo y tipografía */
    .main { background-color: #f8f9fa; }
    
    /* Estilo de las Tarjetas */
    .nav-card {
        background-color: white;
        padding: 25px;
        border-radius: 15px;
        border-left: 5px solid #2e7d32;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: 0.3s;
        cursor: pointer;
        height: 200px;
        margin-bottom: 20px;
    }
    .nav-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.1);
        border-left: 5px solid #1b5e20;
    }
    .nav-title {
        color: #2e7d32;
        font-size: 22px;
        font-weight: bold;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
    }
    .nav-desc {
        color: #555;
        font-size: 15px;
        line-height: 1.4;
    }
    /* Ajuste para que el botón de Streamlit parezca parte de la tarjeta o sea más discreto */
    .stButton>button {
        background-color: #2e7d32;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
        width: 100%;
        margin-top: 10px;
    }
    .stButton>button:hover {
        background-color: #1b5e20;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# Layout de Cabecera
col_logo, col_text = st.columns([1, 4])
with col_logo:
    if os.path.exists("assets/logo.png"):
        st.image("assets/logo.png", width=180)
with col_text:
    st.markdown("<h1 style='margin-top: 10px;'>Sistema de Gestión de Producción</h1>", unsafe_allow_html=True)
    st.write("Bienvenido al panel central de Protiberia. Selecciona un área de análisis:")

st.divider()

# --- FILA DE TARJETAS DE NAVEGACIÓN ---
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("""
        <div class="nav-card">
            <div class="nav-title">📋 TOMA DE DATOS</div>
            <div class="nav-desc">Registro de pesadas: fecha, lote, operario, sala, cajas, peso bruto y peso neto larva.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Ir a Toma de Datos", key="btn_toma"):
        st.switch_page("pages/00_Toma_Datos.py")

with c2:
    st.markdown("""
        <div class="nav-card">
            <div class="nav-title">📈 Histórico Global</div>
            <div class="nav-desc">Consulta rendimientos consolidados, evolución de lotes antiguos y comparativas de eficiencia.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Ver Histórico", key="btn_hist"):
        st.switch_page("pages/01_Historico.py")

with c3:
    st.markdown("""
        <div class="nav-card">
            <div class="nav-title">📦 Lotes Activos</div>
            <div class="nav-desc">Seguimiento en tiempo real de los lotes en curso, ubicación en pallets y pesaje actual.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Ver Lotes Vivos", key="btn_vivos"):
        st.switch_page("pages/02_Lotes_Activos.py")

with c4:
    st.markdown("""
        <div class="nav-card">
            <div class="nav-title">🚀 Producción Pro</div>
            <div class="nav-desc"><b>Análisis Crítico:</b> Calidad de Larva Gorda (Tipo D) y Ratios de Fertilidad por Hembra.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Ver Calidad D", key="btn_prod"):
        st.switch_page("pages/03_Produccion.py")

# Segunda fila: Tabla Maestra (acceso restringido)
st.markdown("<br>", unsafe_allow_html=True)
c5, _ = st.columns([1, 3])
with c5:
    st.markdown("""
        <div class="nav-card">
            <div class="nav-title">🗄️ Tabla Maestra</div>
            <div class="nav-desc">Acceso protegido. Consulta y analiza todos los registros de toma de datos con SQL.</div>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Ir a Tabla Maestra", key="btn_tabla"):
        st.switch_page("pages/05_Tabla_Maestra.py")

st.markdown("---")
st.caption("Protiberia v2.0 | Control de Calidad y Biología Experimental")
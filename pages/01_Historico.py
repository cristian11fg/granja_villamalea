import streamlit as st
import sys
import os
import pandas as pd
import plotly.express as px

# Configuración de página
st.set_page_config(page_title="Histórico - Protiberia", layout="wide")

# Asegurar rutas para encontrar 'utils'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.carga_datos import cargar_historico_conteo

# --- PARÁMETROS BIOLÓGICOS ---
ADULTOS_POR_BANDEJA = 900
RATIO_HEMBRAS = 0.50
HEMBRAS_POR_BANDEJA = ADULTOS_POR_BANDEJA * RATIO_HEMBRAS

# Estilo y título
st.markdown("<h1 style='color: #2e7d32;'>📈 Análisis de Fertilidad Histórica</h1>", unsafe_allow_html=True)

if st.sidebar.button("🏠 Volver al Inicio"):
    st.switch_page("app.py")

# Carga de datos
df_hist = cargar_historico_conteo('data/raw/Datos_Producción.xlsx')

if df_hist.empty:
    st.error("No se detectan datos en la hoja '3. Conteo de larva'.")
else:
    # --- FILTROS ---
    lotes_disponibles = sorted(df_hist['Lote Huevos Obtenido'].unique())
    seleccion = st.sidebar.multiselect("Seleccionar Lotes:", lotes_disponibles, default=lotes_disponibles[-5:])
    df_f = df_hist[df_hist['Lote Huevos Obtenido'].isin(seleccion)].copy()

    # --- PROCESAMIENTO ---
    # Agrupamos y calculamos KPIs
    resumen_lote = df_f.groupby('Lote Huevos Obtenido').agg({
        'Nº larvas en cajas estimadas': 'sum',
        'Réplica caja por pallet': 'count'
    }).reset_index()

    # Cálculo de ratios
    resumen_lote['larvas_por_bandeja'] = resumen_lote['Nº larvas en cajas estimadas'] / resumen_lote['Réplica caja por pallet']
    resumen_lote['larvas_por_hembra'] = resumen_lote['larvas_por_bandeja'] / HEMBRAS_POR_BANDEJA

    # --- SECCIÓN DE MÉTRICAS ---
    st.subheader(f"🥚 Rendimiento de Puesta (Base: {int(RATIO_HEMBRAS*100)}% Hembras)")
    m1, m2, m3 = st.columns(3)

    # 1. Fertilidad por Hembra (El dato clave)
    val_hembra = resumen_lote['larvas_por_hembra'].mean()
    m1.metric(
        label="🔥 Fertilidad por Hembra",
        value=f"{val_hembra:.2f} larvas/♀️",
        help=f"Promedio de larvas producidas por cada una de las {int(HEMBRAS_POR_BANDEJA)} hembras."
    )

    # 2. Larvas por bandeja con formato español (punto para miles)
    val_bandeja = resumen_lote['larvas_por_bandeja'].mean()
    m2.metric(
        label="📦 Media Larvas / Bandeja",
        value=f"{int(val_bandeja):,}".replace(",", "."),
        help="Media de larvas totales por bandeja de 900 adultos."
    )

    # 3. Producción Total
    total_ciclo = df_f['Nº larvas en cajas estimadas'].sum()
    m3.metric(
        label="🚜 Producción Total",
        value=f"{int(total_ciclo):,}".replace(",", ".") + " und"
    )

    st.divider()

    # --- GRÁFICOS ---
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📊 Fertilidad por Lote (Larvas por Hembra)")
        fig_ef = px.bar(
            resumen_lote, 
            x='Lote Huevos Obtenido', 
            y='larvas_por_hembra',
            color='larvas_por_hembra', 
            color_continuous_scale='YlGn',
            labels={'larvas_por_hembra': 'Larvas por Hembra', 'Lote Huevos Obtenido': 'Lote'},
            text_auto='.2f'
        )
        # Línea de objetivo pro
        fig_ef.add_hline(y=8.0, line_dash="dash", line_color="red", annotation_text="Objetivo Pro (8.0)")
        st.plotly_chart(fig_ef, width='stretch')

    with col2:
        st.subheader("⚖️ Mix de Tamaños")
        df_mix = df_f.groupby('Tamaño de larva')['Porcentaje de tamaños de larva'].mean().reset_index()
        fig_pie = px.pie(
            df_mix, 
            values='Porcentaje de tamaños de larva', 
            names='Tamaño de larva',
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie, width='stretch')

    # Registro final
    with st.expander("🔍 Ver Tabla de Datos Completa"):
        st.dataframe(df_f, width='stretch')
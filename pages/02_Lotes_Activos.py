import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Lotes Activos - VILLA INSECT", layout="wide")

st.markdown("<h1 style='color: #2e7d32;'>📊 Seguimiento de Lotes en Curso</h1>", unsafe_allow_html=True)

ruta_vivos = './data/processed/data_dashboard_viva.csv'

if not os.path.exists(ruta_vivos):
    st.warning("No hay datos procesados. Por favor, importa los Excel de producción primero.")
else:
    df = pd.read_csv(ruta_vivos)
    
    # Filtro lateral
    lotes_sel = st.sidebar.multiselect("Seleccionar Lotes:", df['lote'].unique(), default=df['lote'].unique())
    df_f = df[df['lote'].isin(lotes_sel)]

    # KPIs en tiempo real
    c1, c2, c3, c4 = st.columns(4)
    
    # Eliminamos duplicados por caja para el peso real
    df_cajas = df_f.drop_duplicates(subset=['lote', 'pallet_id', 'caja'])
    total_kg = df_cajas['kg_larva'].sum()
    total_cajas = len(df_cajas)
    kg_por_caja = total_kg / total_cajas if total_cajas > 0 else 0
    
    c1.metric("Kg Totales", f"{total_kg:.2f} kg")
    c2.metric("Cajas Procesadas", total_cajas)
    c3.metric("Rendimiento (Kg/Caja)", f"{kg_por_caja:.3f}")
    c4.metric("Lotes Activos", len(lotes_sel))

    st.divider()

    # Gráficos de producción
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("📦 Producción por Pallet")
        df_pallets = df_cajas.groupby(['lote', 'pallet_id'])['kg_larva'].sum().reset_index()
        fig_bar = px.bar(df_pallets, x='pallet_id', y='kg_larva', color='lote',
                         barmode='group', text_auto='.2f',
                         title="Kg de Larva Limpia por Pallet")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("📏 Calidad (Distribución)")
        # Sumamos gramos de muestreo para ver qué talla domina
        fig_donut = px.pie(df_f, values='g_muestreo', names='tamano_larva', hole=0.4,
                           color_discrete_map={'B': '#2e7d32', 'C': '#81c784', 'D': '#a5d6a7'})
        st.plotly_chart(fig_donut, use_container_width=True)

    # Tabla de datos crudos
    with st.expander("🔍 Ver datos completos del lote"):
        st.table(df_f.head(10))
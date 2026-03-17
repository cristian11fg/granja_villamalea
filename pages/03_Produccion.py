import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

st.set_page_config(page_title="KPIs Producción - VILLA INSECT", layout="wide")

# --- BARRA LATERAL: PARÁMETROS DE CONFIGURACIÓN ---
st.sidebar.header("⚙️ Parámetros de Referencia")

with st.sidebar.expander("🎯 Objetivos Biológicos", expanded=True):
    n_huevos_box = st.number_input("Huevos por caja", value=8500, step=100)
    tasa_eclosion = st.slider("Tasa de eclosión", 0.0, 1.0, 0.8)
    peso_objetivo_d = st.number_input("Peso larva D (g)", value=0.135, format="%.3f")
    semanas_ciclo_ref = st.slider("Semanas de ciclo (Ref)", 10, 15, 12)

with st.sidebar.expander("💰 Parámetros Económicos", expanded=True):
    coste_caja_manual = st.number_input("Coste por caja (€)", value=1.45, format="%.2f")

# --- LÓGICA DE CÁLCULO ---
larvas_esperadas = n_huevos_box * tasa_eclosion

st.title("🚀 Dashboard de Rendimiento Estratégico")
st.info(f"💡 **Simulación:** Basada en una eclosión esperada de **{int(larvas_esperadas):,}** larvas por caja.")

# Carga de datos
if os.path.exists('data/processed/data_dashboard_viva.csv'):
    df = pd.read_csv('data/processed/data_dashboard_viva.csv')
    lotes_sel = st.sidebar.multiselect("Filtrar Lotes:", df['lote'].unique(), default=df['lote'].unique()[-3:])
    df_f = df[df['lote'].isin(lotes_sel)].copy()

    # --- CÁLCULOS DE PRODUCCIÓN REAL ---
    # 1. Biomasa Larva Gorda (Solo Tipo D)
    df_d = df_f[df_f['tamano_larva'] == 'D']
    biomasa_d_total = df_d['kg_larva'].sum()
    
    # 2. Análisis de Ciclo Temporal (Lógica H43)
    # Extraemos la semana del nombre del lote
    def calcular_semanas(row):
        try:
            semana_puesta = int(str(row['lote']).replace('H', ''))
            semana_actual = datetime.now().isocalendar()[1]
            # Si estamos en 2026 y el lote es H43, asumimos que es del año anterior si semana_puesta > semana_actual
            diff = semana_actual - semana_puesta
            if diff < 0: diff += 52 # Ajuste fin de año
            return diff
        except: return semanas_ciclo_ref

    df_f['semanas_reales'] = df_f.apply(calcular_semanas, axis=1)
    semanas_media = df_f['semanas_reales'].mean()

    # 3. Costes Reales vs Simulación
    n_cajas = df_f.drop_duplicates(subset=['lote', 'pallet_id', 'caja']).shape[0]
    total_kg = df_f.drop_duplicates(subset=['lote', 'pallet_id', 'caja'])['kg_larva'].sum()
    coste_total = n_cajas * coste_caja_manual
    coste_kg_real = coste_total / total_kg if total_kg > 0 else 0

    # --- MÉTRICAS PRINCIPALES ---
    st.divider()
    c1, c2, c3, c4, c5 = st.columns(5)
    
    c1.metric("Huevos / Caja", f"{n_huevos_box:,}".replace(",", "."), help="Input de usuario")
    c2.metric("Biomasa D Total", f"{biomasa_d_total:.2f} kg", help="Suma de kg_larva donde el tamaño es D")
    c3.metric("Ciclo Real (Media)", f"{semanas_media:.1f} Sem", delta=f"{semanas_media - semanas_ciclo_ref:.1f}", delta_color="inverse")
    c4.metric("Coste / Caja", f"{coste_caja_manual:.2f} €")
    c5.metric("Coste / Kg", f"{coste_kg_real:.3f} €/kg", delta_color="inverse")

    st.divider()

    # --- GRÁFICOS DE EVOLUCIÓN ---
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("📉 Evolución del Coste de Engorde")
        # Evolución por lote
        df_evol = df_f.groupby('lote').agg({
            'kg_larva': 'sum',
            'caja': 'nunique'
        }).reset_index()
        df_evol['coste_kg'] = (df_evol['caja'] * coste_caja_manual) / df_evol['kg_larva']
        
        fig_coste = px.line(df_evol, x='lote', y='coste_kg', markers=True, 
                            color_discrete_sequence=['#e63946'])
        fig_coste.update_layout(yaxis_title="€ / Kg")
        st.plotly_chart(fig_coste, width='stretch')

    with col_b:
        st.subheader("⚖️ Biomasa Larva D por Lote")
        df_biomasa = df_d.groupby('lote')['kg_larva'].sum().reset_index()
        fig_biomasa = px.bar(df_biomasa, x='lote', y='kg_larva', 
                             text_auto='.2f', color_discrete_sequence=['#2a9d8f'])
        st.plotly_chart(fig_biomasa, width='stretch')

    # --- ANALISIS BIOLÓGICO ---
    st.subheader("🧬 Auditoría de Peso por Larva")
    # Calculamos el peso individual real: kg_larva / n_larvas
    df_peso = df_d[df_d['n_larvas'] > 0].copy()
    df_peso['peso_ind_real'] = (df_peso['kg_larva'] * 1000) / df_peso['n_larvas']
    
    avg_peso_real = df_peso['peso_ind_real'].mean()
    st.write(f"El peso real promedio de tu larva D es de **{avg_peso_real:.4f}g**. "
             f"Tu objetivo es **{peso_objetivo_d}g**.")
    
    if avg_peso_real < peso_objetivo_d:
        st.warning(f"⚠️ Estás un {((peso_objetivo_d - avg_peso_real)/peso_objetivo_d)*100:.1f}% por debajo del peso objetivo.")

else:
    st.error("No se han encontrado datos procesados. Por favor, asegúrate de importar los archivos de cosecha.")
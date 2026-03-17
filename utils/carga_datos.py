import pandas as pd
import numpy as np

def cargar_historico_conteo(ruta_excel):
    try:
        # Cargamos detectando la cabecera automáticamente
        df_raw = pd.read_excel(ruta_excel, sheet_name='3. Conteo de larva')
        
        fila_cabecera = 0
        for i, row in df_raw.head(15).iterrows():
            if row.astype(str).str.contains('Fecha conteo', case=False).any():
                fila_cabecera = i + 1
                break
        
        df = pd.read_excel(ruta_excel, sheet_name='3. Conteo de larva', skiprows=fila_cabecera)
        df.columns = [str(c).replace('\n', ' ').strip() for c in df.columns]

        # Identificamos columnas por contenido para que no falle por nombres raros
        col_lote = next((c for c in df.columns if 'Lote' in c and 'Huevos' in c), 'Lote Huevos Obtenido')
        col_larvas = next((c for c in df.columns if 'Nº larvas' in c and 'estimadas' in c), 'Nº larvas en cajas estimadas')
        
        # --- LIMPIEZA NUCLEAR ---
        # 1. Quitamos filas totalmente vacías
        df = df.dropna(subset=[col_lote])
        
        # 2. LIMPIEZA DE LA COLUMNA CON ERROR: 
        # Forzamos a string, quitamos espacios, y luego a número. Los errores (texto) se vuelven NaN y luego 0.
        df[col_larvas] = pd.to_numeric(df[col_larvas].astype(str).str.replace(',', '.').str.strip(), errors='coerce').fillna(0)
        
        # 3. Forzamos que el Lote sea siempre Texto (para evitar errores al agrupar)
        df[col_lote] = df[col_lote].astype(str).str.strip()

        # Renombrado estándar para las gráficas
        df = df.rename(columns={
            col_lote: 'Lote Huevos Obtenido',
            col_larvas: 'Nº larvas en cajas estimadas'
        })
        
        # Otras limpiezas rápidas
        if 'Kg larva/caja' in df.columns:
            df['Kg larva/caja'] = pd.to_numeric(df['Kg larva/caja'], errors='coerce').fillna(0)

        return df
    
    except Exception as e:
        print(f"Error crítico cargando histórico: {e}")
        return pd.DataFrame()
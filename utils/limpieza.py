import pandas as pd
import numpy as np

def procesar_muestreo_tenebrio(file_path, lote_id):
    # 1. Cargar el archivo saltando las filas de metadatos (ajustar según el Excel real)
    # Usamos header=None para detectar manualmente las cabeceras
    df_raw = pd.read_excel(file_path, header=None)

    def extraer_pallet(df, start_col, end_col, pallet_name):
        # Extraemos el bloque de columnas del pallet
        sub_df = df.iloc[:, start_col:end_col].copy()
        
        # Buscamos la fila donde empiezan los datos reales (ej. donde dice 'Caja')
        # Normalmente es la fila 3 o 4 en tus H40/H43
        header_row_idx = sub_df[sub_df.iloc[:, 0] == "Caja"].index[0]
        sub_df.columns = sub_df.iloc[header_row_idx]
        sub_df = sub_df.iloc[header_row_idx + 1:].reset_index(drop=True)
        
        # Limpieza: Rellenar el número de caja hacia abajo (ffill)
        sub_df['Caja'] = pd.to_numeric(sub_df['Caja'], errors='coerce')
        sub_df['Caja'] = sub_df['Caja'].ffill()
        
        # Añadir metadatos
        sub_df['pallet_id'] = pallet_name
        sub_df['lote_id'] = lote_id
        
        # Eliminar filas que no tengan datos de peso o tamaño (basura del Excel)
        sub_df = sub_df.dropna(subset=['Tamaño de larva'])
        
        return sub_df

    # En H40/H43, Pallet 1 suele estar en col 1-8 y Pallet 2 en 10-17 aprox.
    # Esto lo automatizaremos buscando la palabra "Pallet"
    p1 = extraer_pallet(df_raw, 1, 9, "Pallet 1")
    p2 = extraer_pallet(df_raw, 10, 18, "Pallet 2")

    # Unimos todo
    df_final = pd.concat([p1, p2], ignore_index=True)
    
    # Normalizamos nombres de columnas a algo "amigable"
    df_final.columns = [col.lower().replace(" ", "_").replace("/", "_").replace("+", "_") for col in df_final.columns]
    
    return df_final

# Uso: df_maestro = procesar_muestreo_tenebrion("H40.xlsx", "H40")
import os
import re
import sqlite3
from datetime import datetime, timedelta

import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_PATH = os.path.join(BASE_DIR, "data", "raw", "Datos_Prod._Productividad_Huevos.xlsx")
DB_PATH = os.path.join(BASE_DIR, "data", "toma_datos.db")


def normalizar_texto(valor):
    if pd.isna(valor):
        return ""
    return str(valor).strip().lower()


def extraer_num_semana(nombre_lote):
    m = re.match(r"^\s*[Hh]\s*-?\s*(\d{1,2})\s*$", str(nombre_lote))
    return int(m.group(1)) if m else None


def fecha_estimada_desde_lote(semana_lote, year_base=None):
    if year_base is None:
        year_base = datetime.now().year
    inicio_lote = datetime.fromisocalendar(year_base, semana_lote, 1).date()
    return inicio_lote + timedelta(weeks=12)


def obtener_bloques_columnas(header_row):
    bloques = []
    for idx, val in enumerate(header_row):
        t = normalizar_texto(val)
        if t == "caja":
            bruto = idx + 1
            neto = idx + 2
            if bruto < len(header_row) and neto < len(header_row):
                t_bruto = normalizar_texto(header_row[bruto])
                t_neto = normalizar_texto(header_row[neto])
                if "larva+frass" in t_bruto and "kg larva/caja" in t_neto:
                    bloques.append((idx, bruto, neto))
    return bloques


def resumir_lote_desde_hoja(df_raw):
    if df_raw.empty:
        return 0, 0.0, 0.0

    header_idx = None
    bloques = []
    for i in range(min(40, len(df_raw))):
        row = df_raw.iloc[i].tolist()
        bloques_i = obtener_bloques_columnas(row)
        if bloques_i:
            header_idx = i
            bloques = bloques_i
            break

    if header_idx is None or not bloques:
        return 0, 0.0, 0.0

    filas = []
    data = df_raw.iloc[header_idx + 1 :].copy()
    for caja_col, bruto_col, neto_col in bloques:
        sub = data[[caja_col, bruto_col, neto_col]].copy()
        sub.columns = ["caja", "peso_bruto", "peso_neto_larva"]
        sub["caja"] = pd.to_numeric(sub["caja"], errors="coerce")
        sub["peso_bruto"] = pd.to_numeric(sub["peso_bruto"], errors="coerce")
        sub["peso_neto_larva"] = pd.to_numeric(sub["peso_neto_larva"], errors="coerce")
        sub = sub[sub["caja"].notna() & (sub["peso_bruto"].notna() | sub["peso_neto_larva"].notna())]
        filas.append(sub)

    if not filas:
        return 0, 0.0, 0.0

    all_boxes = pd.concat(filas, ignore_index=True)
    n_cajas = int(len(all_boxes))
    peso_bruto = float(all_boxes["peso_bruto"].fillna(0).sum())
    peso_neto = float(all_boxes["peso_neto_larva"].fillna(0).sum())
    return n_cajas, round(peso_bruto, 3), round(peso_neto, 3)


def resumir_desde_df_con_columnas(df_sheet):
    if df_sheet.empty:
        return 0, 0.0, 0.0

    cols = list(df_sheet.columns)
    norm = {c: normalizar_texto(c) for c in cols}

    candidatos_cajas = [
        c
        for c in cols
        if ("cajas" in norm[c])
        and ("lotes" not in norm[c])
        and ("larvas" not in norm[c])
        and ("estimadas" not in norm[c])
    ]
    if not candidatos_cajas:
        candidatos_cajas = [
            c
            for c in cols
            if ("cajas" in norm[c]) and ("lotes" not in norm[c]) and ("larvas" not in norm[c])
        ]
    candidatos_bruto = [c for c in cols if ("frass" in norm[c]) and (("promedio" in norm[c]) or ("kg caja con" in norm[c]))]
    candidatos_neto = [c for c in cols if (("sin frass" in norm[c]) or ("kg caja sin" in norm[c]) or ("kg larva/caja" in norm[c]))]

    mejor = (0, 0.0, 0.0)
    for c_cajas in candidatos_cajas:
        for c_bruto in candidatos_bruto:
            for c_neto in candidatos_neto:
                sub = df_sheet[[c_cajas, c_bruto, c_neto]].copy()
                sub.columns = ["n_cajas", "bruto_prom", "neto_prom"]
                sub["n_cajas"] = pd.to_numeric(sub["n_cajas"], errors="coerce")
                sub["bruto_prom"] = pd.to_numeric(sub["bruto_prom"], errors="coerce")
                sub["neto_prom"] = pd.to_numeric(sub["neto_prom"], errors="coerce")
                sub = sub[sub["n_cajas"].notna() & sub["n_cajas"].gt(0) & sub["n_cajas"].lt(1000)]
                sub = sub[sub["bruto_prom"].notna() | sub["neto_prom"].notna()]
                if sub.empty:
                    continue

                n_cajas = int(sub["n_cajas"].sum())
                peso_bruto = float((sub["n_cajas"] * sub["bruto_prom"].fillna(0)).sum())
                peso_neto = float((sub["n_cajas"] * sub["neto_prom"].fillna(0)).sum())
                candidato = (n_cajas, round(peso_bruto, 3), round(peso_neto, 3))
                if candidato[0] > mejor[0]:
                    mejor = candidato

    return mejor


def resumir_lote_desde_tabla_resumen(df_raw):
    if df_raw.empty:
        return 0, 0.0, 0.0

    mejor = (0, 0.0, 0.0)
    for i in range(min(25, len(df_raw))):
        header = df_raw.iloc[i].tolist()
        header_txt = [normalizar_texto(v) for v in header]
        if not any("cajas" in t for t in header_txt):
            continue
        if not any(("frass" in t) or ("larva/caja" in t) for t in header_txt):
            continue

        df_sheet = df_raw.iloc[i + 1 :].copy()
        df_sheet.columns = header
        candidato = resumir_desde_df_con_columnas(df_sheet)
        if candidato[0] > mejor[0]:
            mejor = candidato

    return mejor


def construir_resumen_historico():
    xls = pd.ExcelFile(EXCEL_PATH)
    lotes = []

    for sheet in xls.sheet_names:
        semana = extraer_num_semana(sheet)
        if semana is None:
            continue

        # Metodo 1: parseo de cajas detalladas por pallet.
        df_raw = pd.read_excel(EXCEL_PATH, sheet_name=sheet, header=None)
        n_cajas, peso_bruto, peso_neto = resumir_lote_desde_hoja(df_raw)

        # Metodo 2 (fallback): tabla de resumen con cabecera dinamica.
        if n_cajas == 0 and peso_bruto == 0 and peso_neto == 0:
            try:
                n_cajas, peso_bruto, peso_neto = resumir_lote_desde_tabla_resumen(df_raw)
            except Exception:
                n_cajas, peso_bruto, peso_neto = 0, 0.0, 0.0

        if n_cajas == 0 and peso_bruto == 0 and peso_neto == 0:
            continue

        lote_nombre = f"H-{semana}"
        fecha_estimada = fecha_estimada_desde_lote(semana)
        lotes.append(
            {
                "fecha": str(fecha_estimada),
                "lote": lote_nombre,
                "operario": "Carga Historica",
                "sala": 0,
                "n_cajas": n_cajas,
                "peso_bruto": peso_bruto,
                "peso_neto_larva": peso_neto,
            }
        )

    return pd.DataFrame(lotes).sort_values(by=["fecha", "lote"]).reset_index(drop=True)


def insertar_en_sqlite(df):
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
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
        """
    )
    # Reemplaza solo la carga historica para que sea repetible.
    cur.execute("DELETE FROM toma_datos WHERE operario = ?", ("Carga Historica",))
    cur.executemany(
        """
        INSERT INTO toma_datos (fecha, lote, operario, sala, n_cajas, peso_bruto, peso_neto_larva)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        df[["fecha", "lote", "operario", "sala", "n_cajas", "peso_bruto", "peso_neto_larva"]].itertuples(index=False, name=None),
    )
    conn.commit()
    conn.close()


def main():
    df = construir_resumen_historico()
    if df.empty:
        print("No se detectaron lotes validos en el Excel.")
        return
    insertar_en_sqlite(df)
    print("Carga historica completada.")
    print(df.to_string(index=False))
    print(f"Total lotes insertados: {len(df)}")


if __name__ == "__main__":
    main()

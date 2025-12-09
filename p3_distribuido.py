

"""
p3_distribuido.py
- Procesa ventas.csv en chunks de 1000 filas
- En cada chunk calcula Subtotal y un Impuesto según Total:
    10% si Total < 5000
    15% si Total entre 5000–20000
    18% si Total > 20000
- Acumula el Total_Final global
- Usa un diccionario para acumular ventas por producto
- Muestra:
    Total Final Global
    Top 5 productos más vendidos
    El chunk con mayor contribución en ventas
"""
import pandas as pd
import numpy as np
import math
import sys
from collections import defaultdict

def impuesto_por_total(total):
    if total < 5000:
        return 0.10
    if total <= 20000:
        return 0.15
    return 0.18

def main():
    ventas_path = 'ventas.csv'
    productos_path = 'productos.csv'
    chunksize = 1000

    prod_sales = defaultdict(float)  # producto_id -> suma total
    prod_counts = defaultdict(int)
    total_final_global = 0.0

    chunk_id = 0
    chunk_contribuciones = {}

    try:
        for chunk in pd.read_csv(ventas_path, chunksize=chunksize):
            chunk_id += 1
            # Intentar localizar columnas
            cols_lower = [c.lower() for c in chunk.columns]
            # heurística
            if 'total' in cols_lower:
                total_col = chunk.columns[cols_lower.index('total')]
            else:
                # intentar construir total a partir de cantidad*precio_unitario
                total_col = None
            if 'cantidad' in cols_lower:
                cantidad_col = chunk.columns[cols_lower.index('cantidad')]
            else:
                cantidad_col = chunk.columns[2]  # fallback
            if 'producto_id' in cols_lower:
                producto_col = chunk.columns[cols_lower.index('producto_id')]
            else:
                # buscar cualquier columna que parezca id de producto
                producto_col = chunk.columns[1]

            # Asegurar numéricos
            chunk[cantidad_col] = pd.to_numeric(chunk[cantidad_col], errors='coerce').fillna(0)
            if total_col:
                chunk[total_col] = pd.to_numeric(chunk[total_col], errors='coerce').fillna(0)
                chunk['Subtotal'] = chunk[total_col]  # si Total ya está presente lo usamos como subtotal aproximado
            else:
                # buscar precio
                precio_col = None
                possible = [c for c in chunk.columns if 'precio' in c.lower()]
                if possible:
                    precio_col = possible[0]
                    chunk[precio_col] = pd.to_numeric(chunk[precio_col], errors='coerce').fillna(0)
                    chunk['Subtotal'] = chunk[cantidad_col] * chunk[precio_col]
                else:
                    chunk['Subtotal'] = 0

            # calcular impuesto por fila
            chunk['Impuesto'] = chunk['Subtotal'].apply(lambda t: t * impuesto_por_total(t))
            chunk['Total_Final'] = chunk['Subtotal'] + chunk['Impuesto']

            # Acumular totales
            chunk_total = chunk['Total_Final'].sum()
            total_final_global += chunk_total
            chunk_contribuciones[chunk_id] = chunk_total

            # Acumular por producto
            for _, row in chunk.iterrows():
                pid = row[producto_col]
                prod_sales[pid] += row['Subtotal']
                prod_counts[pid] += int(row[cantidad_col])

    except FileNotFoundError:
        print("ventas.csv no encontrado.")
        sys.exit(1)

    # Top 5 productos más vendidos por cantidad
    top5 = sorted(prod_counts.items(), key=lambda x: x[1], reverse=True)[:5]

    # Chunk con mayor contribución
    if chunk_contribuciones:
        top_chunk = max(chunk_contribuciones.items(), key=lambda x: x[1])
    else:
        top_chunk = (None, 0)

    print(f"Total Final Global: {total_final_global:.2f}")
    print("Top 5 productos más vendidos (producto_id, cantidad):")
    for pid, cnt in top5:
        print(f"  {pid} -> {cnt}")
    print(f"Chunk con mayor contribución en ventas: Chunk {top_chunk[0]} con {top_chunk[1]:.2f}")

if __name__ == '__main__':
    main()

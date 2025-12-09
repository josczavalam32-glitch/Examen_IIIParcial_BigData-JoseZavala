

"""
p2_inconsistencias.py
- Lee integrado_p1.csv o ventas+productos+clientes (si no existe, lee ventas/productos)
- Calcula Subtotal = Cantidad * Precio_Unitario
- Compara Subtotal vs Total y detecta inconsistencias > 5%
- Genera Error_Relativo
- Exporta inconsistencias a inconsistencias.csv
- Muestra métricas solicitadas
"""
import pandas as pd
import numpy as np
import sys

def main():
    try:
        df = pd.read_csv('integrado_p1.py')
    except FileNotFoundError:
        try:
            ventas = pd.read_csv('ventas.csv')
            productos = pd.read_csv('productos.csv')
            clientes = pd.read_csv('clientes.csv')
            df = ventas.merge(clientes, left_on=ventas.columns[1], right_on=clientes.columns[0], how='left')
            df = df.merge(productos, left_on=ventas.columns[2], right_on=productos.columns[0], how='left')
        except Exception as e:
            print("No se encontró 'integrado_p1.py' ni fue posible regenerarlo:", e)
            sys.exit(1)

    # Localizar columnas numéricas clave
    cols = [c.lower() for c in df.columns]
    # intentar inferir
    cantidad_col = None
    precio_col = None
    total_col = None
    for c in df.columns:
        cn = c.lower()
        if 'cant' in cn and cantidad_col is None:
            cantidad_col = c
        if 'precio' in cn and precio_col is None:
            precio_col = c
        if 'total' in cn or 'importe' in cn and total_col is None:
            total_col = c
    # fallback guesses
    if cantidad_col is None:
        cantidad_col = df.columns[2]
    if precio_col is None:
        # intentar tomar columna 'precio' de productos si está
        precio_col = [c for c in df.columns if 'precio' in c.lower()]
        precio_col = precio_col[0] if precio_col else df.columns[-2]
    if total_col is None:
        total_col = df.columns[3]

    df[cantidad_col] = pd.to_numeric(df[cantidad_col], errors='coerce').fillna(0)
    df[precio_col] = pd.to_numeric(df[precio_col], errors='coerce').fillna(0)
    df[total_col] = pd.to_numeric(df[total_col], errors='coerce').fillna(0)

    df['Subtotal'] = df[cantidad_col] * df[precio_col]
    # Evitar division por cero; cuando Subtotal == 0 y Total == 0 -> error relativo 0
    df['Error_Relativo'] = (df['Subtotal'] - df[total_col]).abs() / df[['Subtotal', total_col]].max(axis=1)
    df['Error_Relativo'] = df['Error_Relativo'].fillna(0)

    inconsistent = df[df['Error_Relativo'] > 0.05].copy()
    inconsistent.to_csv('inconsistencias.py', index=False)

    total_incons = len(inconsistent)
    avg_error = inconsistent['Error_Relativo'].mean() if total_incons>0 else 0.0
    # Producto con más inconsistencias: asumir columna producto existe
    prod_col = None
    for c in df.columns:
        if 'producto' in c.lower() or 'nombre' in c.lower() and 'producto' in c.lower():
            prod_col = c
            break
    if prod_col is None:
        # usar producto_id si existe
        prod_col = [c for c in df.columns if 'producto' in c.lower()]
        prod_col = prod_col[0] if prod_col else df.columns[0]

    top_producto = None
    if total_incons>0:
        top_producto = inconsistent.groupby(prod_col).size().sort_values(ascending=False).idxmax()

    print(f"Total de registros inconsistentes: {total_incons}")
    print(f"Promedio del error relativo (solo inconsistentes): {avg_error:.4f}")
    print(f"Producto con más inconsistencias: {top_producto}")
    print("\\nArchivo 'inconsistencias.csv' generado.")

if __name__ == '__main__':
    main()

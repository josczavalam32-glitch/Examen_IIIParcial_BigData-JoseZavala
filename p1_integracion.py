

"""
p1_integracion.py
- Lee ventas.csv, clientes.csv y productos.csv
- Elimina filas con producto/cliente no existentes
- Corrige tipos en Cantidad, Precio_Unitario y Total (valores inválidos -> promedio)
- Integra ventas + clientes + productos
- Informa cantidad de filas rechazadas y finales
- Muestra primeras 10 filas
"""
import pandas as pd
import numpy as np
import sys

def to_numeric_with_mean(series):
    # Convierte a numérico; reemplaza valores no convertibles por NaN
    s = pd.to_numeric(series, errors='coerce')
    mean = s.mean()
    s = s.fillna(mean)
    return s

def main():
    ventas_path = 'ventas.csv'
    clientes_path = 'clientes.csv'
    productos_path = 'productos.csv'

    try:
        ventas = pd.read_csv(ventas_path)
        clientes = pd.read_csv(clientes_path)
        productos = pd.read_csv(productos_path)
    except Exception as e:
        print("Error al leer archivos:", e)
        sys.exit(1)

    original_rows = len(ventas)

    # Normalizar nombres de columnas esperadas (soportar varias variantes)
    ventas = ventas.rename(columns={c: c.strip() for c in ventas.columns})
    ventas_cols = {c.lower(): c for c in ventas.columns}

    # Buscamos columnas clave
    # Esperamos: venta_id, cliente_id, producto_id, cantidad, precio_unitario (o precio), total
    ci = ventas_cols.get('cliente_id', ventas_cols.get('cliente', None))
    pi = ventas_cols.get('producto_id', ventas_cols.get('producto', None))
    cantidad_col = ventas_cols.get('cantidad', ventas_cols.get('cant', ventas_cols.get('qty', None)))
    precio_col = ventas_cols.get('precio_unitario', ventas_cols.get('precio', ventas_cols.get('precio_unit', None)))
    total_col = ventas_cols.get('total', ventas_cols.get('importe', None))

    if not ci or not pi:
        print("Las columnas cliente_id/ producto_id no se encontraron en ventas.csv")
        sys.exit(1)

    # Filtrar productos existentes
    productos_ids = set(productos.iloc[:,0].astype(type(ventas[pi].iloc[0]) if len(ventas)>0 else int))
    before = len(ventas)
    ventas = ventas[ventas[pi].isin(productos.iloc[:,0])]
    removed_products = before - len(ventas)

    # Filtrar clientes existentes
    before = len(ventas)
    ventas = ventas[ventas[ci].isin(clientes.iloc[:,0])]
    removed_clients = before - len(ventas)

    # Asegurar columnas numéricas existentes; si faltan, crear basadas en heurística
    if cantidad_col is None:
        if 'cantidad' not in ventas.columns:
            ventas['cantidad'] = 1
            cantidad_col = 'cantidad'
    if precio_col is None:
        # intentar inferir buscando 'precio' en productos
        if 'precio' in productos.columns:
            ventas['precio_unitario'] = ventas[pi].map(productos.set_index(productos.columns[0])['precio'])
            precio_col = 'precio_unitario'
    if total_col is None:
        ventas['total'] = ventas.get('total', ventas.get('importe', pd.Series([np.nan]*len(ventas))))
        total_col = 'total'

    # Corregir tipos: Cantidad, Precio_Unitario, Total (valores inválidos -> promedio)
    ventas[cantidad_col] = pd.to_numeric(ventas[cantidad_col], errors='coerce')
    ventas[precio_col] = pd.to_numeric(ventas[precio_col], errors='coerce')
    ventas[total_col] = pd.to_numeric(ventas[total_col], errors='coerce')

    # Reemplazar NaN por promedio de la columna
    for col in [cantidad_col, precio_col, total_col]:
        if col in ventas.columns:
            mean = ventas[col].mean()
            ventas[col] = ventas[col].fillna(mean)

    # Merge ventas + clientes (sobre cliente_id)
    merged = ventas.merge(clientes, left_on=ci, right_on=clientes.columns[0], how='left', suffixes=('','_cliente'))
    # Merge ventas + productos
    merged = merged.merge(productos, left_on=pi, right_on=productos.columns[0], how='left', suffixes=('','_producto'))

    final_rows = len(merged)
    rejected = original_rows - final_rows

    print(f"Filas originales en ventas.csv: {original_rows}")
    print(f"Filas rechazadas por producto inexistente: {removed_products}")
    print(f"Filas rechazadas por cliente inexistente: {removed_clients}")
    print(f"Filas finales después de integración: {final_rows}")
    print("\nPrimeras 10 filas del DataFrame final:")
    with pd.option_context('display.max_columns', None, 'display.width', 200):
        print(merged.head(10).to_string(index=False))

    # Guardar resultado integrado
    merged.to_csv('integrado_p1.csv', index=False)
    print("\\nArchivo 'integrado_p1.csv' generado.")

if __name__ == '__main__':
    main()

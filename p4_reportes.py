

"""
p4_reportes.py
- Genera agrupaciones por Cliente, Producto, Ciudad, Categoría de cliente
- Obtiene métricas: Suma del Total, Promedio Precio_Unitario, Cantidad de compras
- Ordena por Ciudad (asc) y Total (desc)
- Exporta a reporte_multinivel.csv
- Indica ciudad con mayor volumen total y cliente con mayor variedad de productos
"""
import pandas as pd
import sys

def main():
    try:
        df = pd.read_csv('integrado_p1.csv')
    except Exception:
        # intentar merge básico desde ventas/clientes/productos
        try:
            ventas = pd.read_csv('ventas.csv')
            clientes = pd.read_csv('clientes.csv')
            productos = pd.read_csv('productos.csv')
            df = ventas.merge(clientes, left_on=ventas.columns[1], right_on=clientes.columns[0], how='left')
            df = df.merge(productos, left_on=ventas.columns[2], right_on=productos.columns[0], how='left')
        except Exception as e:
            print("No fue posible cargar/crear integrado:", e)
            sys.exit(1)

    cols_lower = [c.lower() for c in df.columns]
    # Localizar columnas
    cliente_col = next((c for c in df.columns if 'cliente' in c.lower() and 'id' in c.lower()), None)
    if cliente_col is None:
        # intentar primera columna de clientes
        cliente_col = df.columns[0]
    producto_col = next((c for c in df.columns if 'producto' in c.lower()), df.columns[1])
    ciudad_col = next((c for c in df.columns if 'ciudad' in c.lower()), None)
    categoria_col = next((c for c in df.columns if 'categoria' in c.lower() or 'tipo' in c.lower()), None)

    # Buscar columnas númericas
    total_col = next((c for c in df.columns if 'total' in c.lower()), None)
    precio_col = next((c for c in df.columns if 'precio' in c.lower()), None)
    cantidad_col = next((c for c in df.columns if 'cant' in c.lower()), None)

    if total_col is None:
        df['Total'] = df.get('total', 0)
        total_col = 'Total'
    if precio_col is None:
        df['Precio_Unitario'] = df.get('precio', 0)
        precio_col = 'Precio_Unitario'
    if cantidad_col is None:
        df['Cantidad'] = df.get('cantidad', 1)
        cantidad_col = 'Cantidad'

    # Asegurar tipos
    df[total_col] = pd.to_numeric(df[total_col], errors='coerce').fillna(0)
    df[precio_col] = pd.to_numeric(df[precio_col], errors='coerce').fillna(0)
    df[cantidad_col] = pd.to_numeric(df[cantidad_col], errors='coerce').fillna(0)

    # Agrupaciones
    reports = []

    # Por cliente
    by_cliente = df.groupby(cliente_col).agg(
        Total=('Total', 'sum'),
        Precio_Unitario_Prom=('Precio_Unitario', 'mean'),
        Cantidad_Compras=('Cantidad', 'count'),
        Variedad_Productos=(''+producto_col, lambda x: x.nunique() if producto_col in df.columns else 0)
    ).reset_index()
    by_cliente['Nivel'] = 'Cliente'
    reports.append(by_cliente)

    # Por producto
    by_producto = df.groupby(producto_col).agg(
        Total=('Total', 'sum'),
        Precio_Unitario_Prom=('Precio_Unitario', 'mean'),
        Cantidad_Compras=('Cantidad', 'count')
    ).reset_index()
    by_producto['Nivel'] = 'Producto'
    reports.append(by_producto)

    # Por ciudad (si existe)
    if ciudad_col:
        by_ciudad = df.groupby(ciudad_col).agg(
            Total=('Total', 'sum'),
            Precio_Unitario_Prom=('Precio_Unitario', 'mean'),
            Cantidad_Compras=('Cantidad', 'count')
        ).reset_index()
        by_ciudad['Nivel'] = 'Ciudad'
        reports.append(by_ciudad)
    else:
        by_ciudad = None

    # Por categoria de cliente (si existe)
    if categoria_col:
        by_categoria = df.groupby(categoria_col).agg(
            Total=('Total', 'sum'),
            Precio_Unitario_Prom=('Precio_Unitario', 'mean'),
            Cantidad_Compras=('Cantidad', 'count')
        ).reset_index()
        by_categoria['Nivel'] = 'Categoria'
        reports.append(by_categoria)
    else:
        by_categoria = None

    # Concatenar y exportar
    report_multi = pd.concat(reports, sort=False, ignore_index=True)
    # Ordenar por ciudad asc y total desc -> aplicable solo si 'Ciudad' existe como columna en report_multi
    if by_ciudad is not None:
        report_multi = report_multi.sort_values(by=['Nivel', 'Total'], ascending=[True, False])
    report_multi.to_csv('reporte_multinivel.csv', index=False)

    # Ciudad con mayor volumen total
    ciudad_mayor = None
    if by_ciudad is not None and not by_ciudad.empty:
        ciudad_mayor = by_ciudad.loc[by_ciudad['Total'].idxmax(), ciudad_col]

    # Cliente con mayor variedad de productos
    cliente_variedad = by_cliente.loc[by_cliente['Variedad_Productos'].idxmax(), cliente_col]

    print("Reporte multinivel guardado en 'reporte_multinivel.csv'")
    print(f"Ciudad con mayor volumen total: {ciudad_mayor}")
    print(f"Cliente con mayor variedad de productos: {cliente_variedad}")

if __name__ == '__main__':
    main()

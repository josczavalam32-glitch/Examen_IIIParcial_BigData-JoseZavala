

"""
p5_exportacion_avanzada.py
- Exporta registros en subcarpetas según producto:
    salidas/Producto=NombreProducto/archivo.csv
- Genera un resumen.txt en cada carpeta con:
    Total de ventas del producto
    Cantidad de registros
    Precio Unitario promedio
- Genera un resumen global (CSV) con métricas por producto
- Limpia nombres de carpetas y archivos de caracteres inválidos
"""
import pandas as pd
import os
import re
import sys

def clean_name(s):
    # Eliminar comillas, caracteres no válidos y espacios múltiples
    s = str(s)
    s = s.strip()
    s = re.sub(r'[<>:"/\\\\|?*]', '', s)
    s = re.sub(r'\\s+', '_', s)
    s = s.replace('"','').replace("'",'')
    return s

def main():
    try:
        df = pd.read_csv('integrado_p1.csv')
    except Exception:
        try:
            ventas = pd.read_csv('ventas.csv')
            clientes = pd.read_csv('clientes.csv')
            productos = pd.read_csv('productos.csv')
            df = ventas.merge(clientes, left_on=ventas.columns[1], right_on=clientes.columns[0], how='left')
            df = df.merge(productos, left_on=ventas.columns[2], right_on=productos.columns[0], how='left')
        except Exception as e:
            print("No fue posible cargar datos:", e)
            sys.exit(1)

    # intentar localizar nombre producto y columnas numéricas
    producto_col = next((c for c in df.columns if 'producto' in c.lower() and ('nombre' in c.lower() or 'name' in c.lower())), None)
    if producto_col is None:
        # fallback: buscar columna que parezca nombre
        producto_col = next((c for c in df.columns if 'name' in c.lower() or 'nombre' in c.lower()), df.columns[1])

    total_col = next((c for c in df.columns if 'total' in c.lower()), df.columns[0])
    precio_col = next((c for c in df.columns if 'precio' in c.lower()), None)
    cantidad_col = next((c for c in df.columns if 'cant' in c.lower()), None)

    df[total_col] = pd.to_numeric(df[total_col], errors='coerce').fillna(0)
    if precio_col:
        df[precio_col] = pd.to_numeric(df[precio_col], errors='coerce').fillna(0)
    if cantidad_col:
        df[cantidad_col] = pd.to_numeric(df[cantidad_col], errors='coerce').fillna(0)
    else:
        df['cantidad_export'] = 1
        cantidad_col = 'cantidad_export'

    salida_root = 'salidas'
    os.makedirs(salida_root, exist_ok=True)

    resumen_global = []

    for prod, group in df.groupby(producto_col):
        clean_prod = clean_name(prod)
        carpeta = os.path.join(salida_root, f"Producto={clean_prod}")
        os.makedirs(carpeta, exist_ok=True)
        archivo = os.path.join(carpeta, 'archivo.csv')
        group.to_csv(archivo, index=False)

        total_ventas = group[total_col].sum()
        cantidad_registros = len(group)
        precio_prom = group[precio_col].mean() if precio_col else 0

        resumen_txt = f"Total de ventas: {total_ventas}\\nCantidad de registros: {cantidad_registros}\\nPrecio unitario promedio: {precio_prom}\\n"
        with open(os.path.join(carpeta, 'resumen.txt'), 'w', encoding='utf-8') as f:
            f.write(resumen_txt)

        resumen_global.append({
            'producto': prod,
            'total_ventas': total_ventas,
            'cantidad_registros': cantidad_registros,
            'precio_unitario_promedio': precio_prom
        })

    resumen_df = pd.DataFrame(resumen_global)
    resumen_df.to_csv(os.path.join(salida_root, 'resumen_global.csv'), index=False)

    print(f"Exportaciones realizadas en la carpeta '{salida_root}'.")
    print("Resumen global guardado en 'salidas/resumen_global.csv'.")

if __name__ == '__main__':
    main()

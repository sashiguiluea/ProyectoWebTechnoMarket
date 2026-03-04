import os
import json
import csv
from flask import Flask, render_template, url_for, request, redirect, flash
from form import ProductoForm
from inventario.bd import init_db
from inventario.inventario import Inventario

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mi_clave_secreta'

# Inicializar base de datos e inventario
init_db()
inventario = Inventario()
inventario.cargar_desde_db()

# --- Rutas principales ---
@app.route('/')
def inicio():
    return render_template("index.html")

@app.route('/usuario/<nombre>')
def usuario(nombre):
    return f'Bienvenido, {nombre}!'

@app.route('/contactos')
def contact():
    return render_template("contactos.html")

@app.route('/about')
def about():
    return render_template("about.html")

# --- CRUD Productos ---
@app.route('/productos/nuevo', methods=['GET', 'POST'])
def producto_nuevo():
    form = ProductoForm()
    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        cantidad = form.cantidad.data
        precio = float(form.precio.data)

        # Guardar en inventario (SQLite)
        inventario.agregar_producto(nombre, descripcion, cantidad, precio)

        # Sincronizar archivos
        sincronizar_archivos()

        flash('Producto agregado exitosamente', 'success')
        return redirect(url_for('productos_listar'))
    return render_template('producto_form.html', form=form, accion="nuevo")

@app.route('/productos', methods=['GET', 'POST'])
def productos_listar():
    inventario.cargar_desde_db()
    productos = list(inventario.productos.values())

    # Manejo de búsqueda
    if request.method == 'POST':
        texto_busqueda = request.form.get('buscar', '').strip()
        if texto_busqueda:
            resultados = inventario.buscar_por_nombre(texto_busqueda)
            productos = [inventario.productos[p[0]] for p in resultados]
            flash(f'{len(productos)} producto(s) encontrado(s)', 'info')

    return render_template('productos.html', productos=productos)

@app.route('/productos/editar/<int:id>', methods=['GET', 'POST'])
def producto_editar(id):
    producto = inventario.productos.get(id)
    if not producto:
        flash('Producto no encontrado', 'danger')
        return redirect(url_for('productos_listar'))
    
    form = ProductoForm(obj=producto)
    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        cantidad = form.cantidad.data
        precio = float(form.precio.data)
        inventario.actualizar_producto(id, nombre, descripcion, cantidad, precio)

        # Sincronizar archivos
        sincronizar_archivos()

        flash('Producto actualizado exitosamente', 'success')
        return redirect(url_for('productos_listar'))
    
    return render_template('producto_form.html', form=form, accion="editar", producto=producto)

@app.route('/productos/eliminar/<int:id>', methods=['POST'])
def producto_eliminar(id):
    inventario.eliminar_producto(id)

    # Sincronizar archivos
    sincronizar_archivos()

    flash('Producto eliminado exitosamente', 'success')
    return redirect(url_for('productos_listar'))

# --- Nueva ruta para mostrar datos en todos los formatos ---
@app.route('/datos')
def mostrar_datos():
    datos_txt = leer_de_txt()
    datos_json = leer_de_json()
    datos_csv = leer_de_csv()
    inventario.cargar_desde_db()
    datos_db = list(inventario.productos.values())

    return render_template(
        'datos.html',
        datos_txt=datos_txt,
        datos_json=datos_json,
        datos_csv=datos_csv,
        datos_db=datos_db
    )

# --- Funciones para Persistencia con Archivos ---
def asegurar_directorio():
    os.makedirs('inventario/data', exist_ok=True)

def sincronizar_archivos():
    asegurar_directorio()
    inventario.cargar_desde_db()
    productos = list(inventario.productos.values())

    # TXT
    with open('inventario/data/datos.txt', 'w', encoding='utf-8') as f:
        for p in productos:
            f.write(f'Nombre: {p.nombre}, Descripción: {p.descripcion}, Cantidad: {p.cantidad}, Precio: {p.precio}\n')

    # JSON
    datos_json = [{'nombre': p.nombre, 'descripcion': p.descripcion, 'cantidad': p.cantidad, 'precio': p.precio} for p in productos]
    with open('inventario/data/datos.json', 'w', encoding='utf-8') as f:
        json.dump(datos_json, f, indent=4, ensure_ascii=False)

    # CSV
    with open('inventario/data/datos.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['nombre', 'descripcion', 'cantidad', 'precio'])
        for p in productos:
            writer.writerow([p.nombre, p.descripcion, p.cantidad, p.precio])

def leer_de_txt():
    asegurar_directorio()
    if not os.path.exists('inventario/data/datos.txt'):
        return []
    with open('inventario/data/datos.txt', 'r', encoding='utf-8') as f:
        return f.readlines()

def leer_de_json():
    asegurar_directorio()
    if not os.path.exists('inventario/data/datos.json') or os.path.getsize('inventario/data/datos.json') == 0:
        return []
    with open('inventario/data/datos.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def leer_de_csv():
    asegurar_directorio()
    if not os.path.exists('inventario/data/datos.csv') or os.path.getsize('inventario/data/datos.csv') == 0:
        return []
    
    datos = []
    with open('inventario/data/datos.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            datos.append(row)
    return datos

if __name__ == '__main__':
    app.run(debug=True)
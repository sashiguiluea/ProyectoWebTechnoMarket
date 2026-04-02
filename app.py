from datetime import timedelta
from sqlite3 import IntegrityError

from flask import Config, Flask, render_template, request, redirect, url_for, flash

from Conexion.conexion import get_db_connection
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config

# --- formularios ---
from forms.categoria_form import CategoriaForm
from forms.producto_form import ProductoForm
from forms.usuario_form import UsuarioForm
from forms.cliente_form import ClienteForm
from forms.venta_form import VentaForm
from forms.detalleventa_form import DetalleVentaForm

# --- servicios ---
from services.producto import *
from services.categoria import *
from services.usuario import *
from services.cliente import *
from services.venta import *
from services.detalleventa import *

# En vez de esto:
# from services.producto import *
# from services.categoria import *
# from services.usuario import *
# from services.cliente import *

# Usa esto:
import services.producto as svc_producto
import services.categoria as svc_categoria
import services.usuario as svc_usuario
import services.cliente as svc_cliente
import services.venta as svc_venta
import services.detalleventa as svc_detalleventa

# --- Imports para PDF ---
from flask import send_file
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from io import BytesIO

# --- Librerías para PDF ---
from flask import send_file
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from datetime import datetime
import os
# --- Configuración Flask ---
app = Flask(__name__)
app.config.from_object(Config)  # ← carga todo desde config.py


# Endurecer cookies/sesión
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",   # usa "Strict" si tu navegación lo permite
    SESSION_COOKIE_SECURE=False,     # pon True en producción con HTTPS
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    REMEMBER_COOKIE_DURATION=timedelta(0),  # sin "recordarme"
)


# Evitar que el navegador cachee páginas (especialmente tras logout)
@app.after_request
def add_no_cache_headers(resp):
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp

# Configuración de conexión MySQL
#app.config['MYSQL_HOST'] = 'localhost'
#app.config['MYSQL_USER'] = 'root'
#app.config['MYSQL_PASSWORD'] = ''
#app.config['MYSQL_DATABASE'] = 'megacompu'

# --- Login Manager ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- Función para cargar el usuario actual ---
@login_manager.user_loader
def load_user(user_id):
    return obtener_objeto_por_id(user_id)

# --- Funciones auxiliares ---
def cargar_categorias():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id_categoria, nombre FROM categorias")
    categorias = cursor.fetchall()
    cursor.close()
    conn.close()
    return [(c['id_categoria'], c['nombre']) for c in categorias]

def cargar_clientes():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id_cliente, nombre FROM clientes")
    clientes = cursor.fetchall()
    cursor.close()
    conn.close()
    return [(c['id_cliente'], c['nombre']) for c in clientes]

def cargar_productos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id_producto, nombre FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conn.close()
    return [(p['id_producto'], p['nombre']) for p in productos]

# --- Rutas principales ---
@app.route('/')
def inicio():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contactos')
def contactos():
    return render_template("contactos.html")

# --- LOGIN ---
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        usuario = obtener_por_email(email)
        if usuario and usuario.validar_password(password):
            login_user(usuario)   # ahora usamos Flask-Login
            flash('Login exitoso','success')
            return redirect(url_for('panel'))
        else:
            flash('Credenciales incorrectas','danger')
    return render_template('auth/login.html')
# --- LOGOUT ---
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada','info')
    return redirect(url_for('inicio'))

# --- PANEL protegido ---
@app.route('/panel')
@login_required
def panel():
    return render_template('panel.html')

# --- CRUD Productos ---
@app.route('/productos')
@login_required
def productos_listar():
    page = request.args.get('page', 1, type=int)
    per_page = 5
    productos, total_pages = svc_producto.obtener_todas(page, per_page)
    return render_template('productos/listar.html', productos=productos, page=page, total_pages=total_pages)

@app.route('/productos/nuevo', methods=['GET','POST'])
@login_required
def producto_nuevo():
    form = ProductoForm()
    form.id_categoria.choices = cargar_categorias()
    if form.validate_on_submit():
        svc_producto.insertar(
            form.nombre.data,
            form.descripcion.data,
            form.cantidad.data,
            form.precio.data,
            form.id_categoria.data
        )
        flash('Producto agregado','success')
        return redirect(url_for('productos_listar'))
    return render_template('productos/formulario.html', form=form, accion="nuevo")

@app.route('/productos/editar/<int:id_producto>', methods=['GET','POST'])
@login_required
def producto_editar(id_producto):
    producto = svc_producto.obtener_por_id(id_producto)
    form = ProductoForm(data=producto)
    form.id_categoria.choices = cargar_categorias()
    if form.validate_on_submit():
        svc_producto.actualizar(
            id_producto,
            form.nombre.data,
            form.descripcion.data,
            form.cantidad.data,
            form.precio.data,
            form.id_categoria.data
        )
        flash('Producto actualizado','success')
        return redirect(url_for('productos_listar'))
    return render_template('productos/formulario.html', form=form, producto=producto, accion="editar")


@app.route('/productos/eliminar/<int:id_producto>', methods=['POST'])
@login_required
def producto_eliminar(id_producto):
    if svc_producto.eliminar(id_producto):
        flash('Producto eliminado correctamente.', 'success')
    else:
        flash('No se puede eliminar el producto porque está relacionado con ventas.', 'danger')
    return redirect(url_for('productos_listar'))


# PDF con ReportLab
# --- Reporte PDF de Productos ---
@app.route('/productos/reporte')
@login_required
def reporte_productos():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    # 🎨 Estilos
    estilo_titulo = ParagraphStyle(
        name='Titulo',
        fontSize=18,
        alignment=1,
        spaceAfter=10
    )

    estilo_subtitulo = ParagraphStyle(
        name='Subtitulo',
        fontSize=12,
        alignment=1,
        spaceAfter=20
    )

    estilo_fecha = ParagraphStyle(
        name='Fecha',
        fontSize=9,
        alignment=2,
        spaceAfter=10
    )

    # 🖼️ LOGO
    ruta_logo = os.path.join('static', 'img', 'logo.png')

    elementos = []

    if os.path.exists(ruta_logo):
        logo = Image(ruta_logo, width=80, height=80)
        logo.hAlign = 'CENTER'
        elementos.append(logo)

    # 🏢 ENCABEZADO
    titulo = Paragraph("REPORTE DE PRODUCTOS", estilo_titulo)
    subtitulo = Paragraph("Sistema de Gestión - Ventas TechnoMarket S.A.", estilo_subtitulo)
    fecha = Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_fecha)

    elementos.append(titulo)
    elementos.append(subtitulo)
    elementos.append(fecha)
    elementos.append(Spacer(1, 10))

    # 📊 DATOS
    productos = svc_producto.obtener_todos()

    data = [['ID', 'Nombre', 'Precio', 'Cantidad']]

    for p in productos:
        data.append([
            p['id_producto'],
            p['nombre'],
            f"${p['precio']:,.2f}",
            p['cantidad']
        ])

    # 📋 TABLA
    tabla = Table(data, hAlign='CENTER')

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2E86C1')),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elementos.append(tabla)

    # 🧾 PIE DE PÁGINA
    elementos.append(Spacer(1, 20))
    pie = Paragraph("Reporte generado automáticamente por el sistema", styles['Normal'])
    elementos.append(pie)

    # 📄 GENERAR PDF
    doc.build(elementos)

    buffer.seek(0)

    return send_file(buffer, download_name="reporte_productos.pdf", as_attachment=True)

# --- CRUD Categorías ---
@app.route('/categorias')
@login_required
def categorias_listar():
    page = request.args.get('page', 1, type=int)
    categorias, total_pages = svc_categoria.obtener_todas(page=page, per_page=5)
    return render_template("categorias/listar.html", categorias=categorias, page=page, total_pages=total_pages)

@app.route('/categorias/nuevo', methods=['GET','POST'])
@login_required
def categoria_nueva():
    form = CategoriaForm()
    if form.validate_on_submit():
        svc_categoria.insertar(
            form.nombre.data, 
            form.marca.data
        )
        flash('Categoría agregada','success')
        return redirect(url_for('categorias_listar'))
    return render_template('categorias/formulario.html', form=form, accion="nuevo")

@app.route('/categorias/editar/<int:id_categoria>', methods=['GET','POST'])
@login_required
def categoria_editar(id_categoria):
    categoria = svc_categoria.obtener_por_id(id_categoria)
    form = CategoriaForm(data=categoria)
    if form.validate_on_submit():
        svc_categoria.actualizar(
            id_categoria, 
            form.nombre.data, 
            form.marca.data
        )
        flash('Categoría actualizada','success')
        return redirect(url_for('categorias_listar'))
    return render_template('categorias/formulario.html', form=form, categoria=categoria, accion="editar")


@app.route('/categorias/eliminar/<int:id_categoria>')
@login_required
def categoria_eliminar(id_categoria):
    try:
        resultado = svc_categoria.eliminar(id_categoria)
        if resultado:
            flash('Categoría eliminada correctamente.', 'success')
        else:
            flash('No se puede eliminar la categoría porque tiene productos asociados.', 'danger')
    except IntegrityError:
        flash('No se puede eliminar la categoría porque tiene productos asociados.', 'danger')
    return redirect(url_for('categorias_listar'))

# PDF con ReportLab
# --- Reporte PDF de Categorías ---
@app.route('/categorias/reporte')
@login_required
def reporte_categorias():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    # 🎨 Estilos
    estilo_titulo = ParagraphStyle(
        name='Titulo',
        fontSize=18,
        alignment=1,
        spaceAfter=10
    )

    estilo_subtitulo = ParagraphStyle(
        name='Subtitulo',
        fontSize=12,
        alignment=1,
        spaceAfter=20
    )

    estilo_fecha = ParagraphStyle(
        name='Fecha',
        fontSize=9,
        alignment=2,
        spaceAfter=10
    )

    # 🖼️ LOGO
    ruta_logo = os.path.join('static', 'img', 'logo.png')

    elementos = []

    if os.path.exists(ruta_logo):
        logo = Image(ruta_logo, width=80, height=80)
        logo.hAlign = 'CENTER'
        elementos.append(logo)

    # 🏢 ENCABEZADO
    titulo = Paragraph("REPORTE DE CATEGORÍAS", estilo_titulo)
    subtitulo = Paragraph("Sistema de Gestión - Ventas TechnoMarket S.A.", estilo_subtitulo)
    fecha = Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_fecha)

    elementos.append(titulo)
    elementos.append(subtitulo)
    elementos.append(fecha)
    elementos.append(Spacer(1, 10))

    # 📊 DATOS
    categorias = svc_categoria.obtener_todas_sin_paginacion()

    data = [['ID', 'Nombre', 'Marca']]

    for c in categorias:
        data.append([
            c['id_categoria'],
            c['nombre'],
            c['marca']
        ])

    # 📋 TABLA
    tabla = Table(data, hAlign='CENTER')

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2E86C1')),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elementos.append(tabla)

    # 🧾 PIE DE PÁGINA
    elementos.append(Spacer(1, 20))
    pie = Paragraph("Reporte generado automáticamente por el sistema", styles['Normal'])
    elementos.append(pie)

    # 📄 GENERAR PDF
    doc.build(elementos)

    buffer.seek(0)

    return send_file(buffer, download_name="reporte_categorias.pdf", as_attachment=True)

# --- CRUD Clientes ---
@app.route('/clientes')
@login_required
def clientes_listar():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    clientes, total_pages = svc_cliente.obtener_todas(page, per_page)
    return render_template('clientes/listar.html', clientes=clientes, page=page, per_page=per_page, total_pages=total_pages)

@app.route('/clientes/nuevo', methods=['GET','POST'])
@login_required
def cliente_nuevo():
    form = ClienteForm()
    if form.validate_on_submit():
        svc_cliente.insertar(
            form.nombre.data,
            form.cedula.data,
            form.telefono.data,
            form.email.data,
            form.direccion.data
        )
        flash('Cliente agregado','success')
        return redirect(url_for('clientes_listar'))
    return render_template('clientes/formulario.html', form=form, accion="nuevo")

@app.route('/clientes/editar/<int:id_cliente>', methods=['GET','POST'])
@login_required
def cliente_editar(id_cliente):
    cliente = svc_cliente.obtener_por_id(id_cliente)
    form = ClienteForm(data=cliente)
    if form.validate_on_submit():
        svc_cliente.actualizar(
            id_cliente,
            form.nombre.data,
            form.cedula.data,
            form.telefono.data,
            form.email.data,
            form.direccion.data
        )
        flash('Cliente actualizado','success')
        return redirect(url_for('clientes_listar'))
    return render_template('clientes/formulario.html', form=form, cliente=cliente, accion="editar")

@app.route('/clientes/eliminar/<int:id_cliente>')
@login_required
def cliente_eliminar(id_cliente):
    if svc_cliente.eliminar(id_cliente):
        flash('Cliente eliminado correctamente.', 'success')
    else:
        flash('No se puede eliminar el cliente porque tiene ventas registradas.', 'danger')
    return redirect(url_for('clientes_listar'))

# PDF con ReportLab
# --- Reporte PDF de Clientes ---
@app.route('/clientes/reporte')
@login_required
def reporte_clientes():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    # 🎨 Estilos
    estilo_titulo = ParagraphStyle(
        name='Titulo',
        fontSize=18,
        alignment=1,
        spaceAfter=10
    )

    estilo_subtitulo = ParagraphStyle(
        name='Subtitulo',
        fontSize=12,
        alignment=1,
        spaceAfter=20
    )

    estilo_fecha = ParagraphStyle(
        name='Fecha',
        fontSize=9,
        alignment=2,
        spaceAfter=10
    )

    # 🖼️ LOGO
    ruta_logo = os.path.join('static', 'img', 'logo.png')

    elementos = []

    if os.path.exists(ruta_logo):
        logo = Image(ruta_logo, width=80, height=80)
        logo.hAlign = 'CENTER'
        elementos.append(logo)

    # 🏢 ENCABEZADO
    titulo = Paragraph("REPORTE DE CLIENTES", estilo_titulo)
    subtitulo = Paragraph("Sistema de Gestión - Ventas TechnoMarket S.A.", estilo_subtitulo)
    fecha = Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_fecha)

    elementos.append(titulo)
    elementos.append(subtitulo)
    elementos.append(fecha)
    elementos.append(Spacer(1, 10))

    # 📊 DATOS
    clientes = svc_cliente.obtener_todos()

    data = [['ID', 'Nombre', 'Cédula', 'Teléfono', 'Email', 'Dirección']]

    for c in clientes:
        data.append([
            c['id_cliente'],
            c['nombre'],
            c['cedula'],
            c['telefono'],
            c['email'],
            c['direccion']
        ])

    # 📋 TABLA
    tabla = Table(data, hAlign='CENTER')

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2E86C1')),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elementos.append(tabla)

    # 🧾 PIE DE PÁGINA
    elementos.append(Spacer(1, 20))
    pie = Paragraph("Reporte generado automáticamente por el sistema", styles['Normal'])
    elementos.append(pie)

    # 📄 GENERAR PDF
    doc.build(elementos)

    buffer.seek(0)

    return send_file(buffer, download_name="reporte_clientes.pdf", as_attachment=True)

# --- CRUD Ventas ---
@app.route('/ventas')
@login_required
def ventas_listar():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    ventas, total_pages = svc_venta.obtener_todas(page, per_page)
    return render_template('ventas/listar.html', ventas=ventas, page=page, per_page=per_page, total_pages=total_pages)

@app.route('/ventas/nuevo', methods=['GET','POST'])
@login_required
def venta_nueva():
    form = VentaForm()
    form.id_cliente.choices = cargar_clientes()
    productos = svc_producto.obtener_todos()

    if form.validate_on_submit():
        productos_ids = request.form.getlist("producto_id")
        cantidades = request.form.getlist("producto_cantidad")

        svc_venta.insertar_con_detalles(
            form.id_cliente.data,
            form.fecha.data,
            form.estado.data,
            productos_ids,
            cantidades
        )
        flash('Venta registrada','success')
        return redirect(url_for('ventas_listar'))

    productos = svc_producto.obtener_todos()
    return render_template('ventas/formulario.html', form=form, productos=productos, accion="nuevo")

@app.route('/ventas/editar/<int:id_venta>', methods=['GET','POST'])
@login_required
def venta_editar(id_venta):
    venta = svc_venta.obtener_por_id(id_venta)
    if not venta:
        flash("Venta no encontrada", "danger")
        return redirect(url_for("ventas_listar"))

    form = VentaForm()
    form.id_cliente.choices = cargar_clientes()

    # 👇 cargar productos
    productos = svc_producto.obtener_todos()

    if form.validate_on_submit():
        svc_venta.actualizar(
            id_venta,
            form.id_cliente.data,
            form.fecha.data,
            form.total.data,
            form.estado.data
        )
        flash("Venta actualizada", "success")
        return redirect(url_for("ventas_listar"))

    # 👇 pasar productos al template
    return render_template(
        "ventas/formulario.html",
        form=form,
        venta=venta,
        productos=productos,
        accion="editar"
    )

@app.route('/ventas/eliminar/<int:id_venta>')
@login_required
def venta_eliminar(id_venta):
    svc_venta.eliminar(id_venta)
    flash('Venta eliminada','info')
    return redirect(url_for('ventas_listar'))

# PDF con ReportLab
# --- Reporte PDF de Ventas ---
@app.route('/ventas/reporte')
@login_required
def reporte_ventas():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    # 🎨 Estilos
    estilo_titulo = ParagraphStyle(
        name='Titulo',
        fontSize=18,
        alignment=1,
        spaceAfter=10
    )

    estilo_subtitulo = ParagraphStyle(
        name='Subtitulo',
        fontSize=12,
        alignment=1,
        spaceAfter=20
    )

    estilo_fecha = ParagraphStyle(
        name='Fecha',
        fontSize=9,
        alignment=2,
        spaceAfter=10
    )

    # 🖼️ LOGO
    ruta_logo = os.path.join('static', 'img', 'logo.png')

    elementos = []

    if os.path.exists(ruta_logo):
        logo = Image(ruta_logo, width=80, height=80)
        logo.hAlign = 'CENTER'
        elementos.append(logo)

    # 🏢 ENCABEZADO
    titulo = Paragraph("REPORTE DE VENTAS", estilo_titulo)
    subtitulo = Paragraph("Sistema de Gestión - Ventas TechnoMarket S.A.", estilo_subtitulo)
    fecha = Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilo_fecha)

    elementos.append(titulo)
    elementos.append(subtitulo)
    elementos.append(fecha)
    elementos.append(Spacer(1, 10))

    # 📊 DATOS
    ventas = svc_venta.obtener_todas_sin_paginacion()

    data = [['ID', 'Cliente', 'Fecha', 'Total', 'Estado']]

    for v in ventas:
        data.append([
            v['id_venta'],
            v['cliente'],
            v['fecha'],
            f"${v['total']:,.2f}",
            v['estado']
        ])

    # 📋 TABLA
    tabla = Table(data, hAlign='CENTER')

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2E86C1')),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elementos.append(tabla)

    # 🧾 PIE DE PÁGINA
    elementos.append(Spacer(1, 20))
    pie = Paragraph("Reporte generado automáticamente por el sistema", styles['Normal'])
    elementos.append(pie)

    # 📄 GENERAR PDF
    doc.build(elementos)

    buffer.seek(0)

    return send_file(buffer, download_name="reporte_ventas.pdf", as_attachment=True)


# --- Detalle de Venta ---
@app.route('/ventas/<int:id_venta>/detalle', methods=['GET','POST'])
def venta_detalle(id_venta):
    form = DetalleVentaForm()
    form.id_producto.choices = cargar_productos()
    if form.validate_on_submit():
        svc_detalleventa.insertar(
            id_venta,
            form.id_producto.data,
            form.cantidad.data,
            form.precio_unitario.data
        )
        flash('Producto agregado a la venta','success')
        return redirect(url_for('venta_detalle', id_venta=id_venta))
    detalles = svc_detalleventa.obtener_por_venta(id_venta)
    return render_template('detalle_ventas/venta_detalle.html', form=form, detalles=detalles, id_venta=id_venta)

# --- CRUD Usuarios ---
@app.route('/usuarios')
@login_required
def usuarios_listar():
    usuarios = svc_usuario.obtener_todos()
    return render_template('usuarios/listar.html', usuarios=usuarios)

@app.route('/usuarios/nuevo', methods=['GET','POST'])
@login_required
def usuario_nuevo():
    form = UsuarioForm()
    if form.validate_on_submit():
        svc_usuario.insertar(form.nombre.data, form.email.data, form.password.data)
        flash('Usuario agregado','success')
        return redirect(url_for('usuarios_listar'))
    return render_template('usuarios/formulario.html', form=form, accion="nuevo")

@app.route('/usuarios/editar/<int:id_usuario>', methods=['GET','POST'])
@login_required
def usuario_editar(id_usuario):
    usuario = svc_usuario.obtener_por_id(id_usuario)  # dict
    form = UsuarioForm(data={'nombre': usuario['nombre'], 'email': usuario['email']})
    
    if form.validate_on_submit():
        if form.password.data:  # si el campo password no está vacío
            svc_usuario.actualizar_con_password(
                id_usuario,
                form.nombre.data,
                form.email.data,
                form.password.data
            )
        else:  # si no se cambia la contraseña
            svc_usuario.actualizar(
                id_usuario,
                form.nombre.data,
                form.email.data
            )
        flash('Usuario actualizado','success')
        return redirect(url_for('usuarios_listar'))
    
    return render_template('usuarios/formulario.html', form=form, usuario=usuario, accion="editar")

@app.route('/usuarios/eliminar/<int:id_usuario>')
@login_required
def usuario_eliminar(id_usuario):
    svc_usuario.eliminar(id_usuario)
    flash('Usuario eliminado','info')
    return redirect(url_for('usuarios_listar'))

# --- Registro de nuevos usuarios (sin login requerido) ---
@app.route('/register', methods=['GET','POST'])
def register():
    form = UsuarioForm()
    if form.validate_on_submit():
        # Verificar si ya existe el email
        existente = svc_usuario.obtener_por_email(form.email.data)
        if existente:
            flash('El email ya está registrado','danger')
            return redirect(url_for('register'))

        # Insertar nuevo usuario con contraseña encriptada
        svc_usuario.insertar(form.nombre.data, form.email.data, form.password.data)
        flash('Usuario registrado exitosamente. Ahora puedes iniciar sesión','success')
        return redirect(url_for('login'))

    return render_template('auth/register.html', form=form)

# --- Punto de entrada ---
if __name__ == '__main__':
    app.run(debug=True)

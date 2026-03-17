from datetime import timedelta

from flask import Flask, render_template, request, redirect, url_for, flash
from models.usuario import Usuario
from models.producto import Producto
from models.categoria import Categoria
from models.cliente import Cliente
from models.venta import Venta
from form import ProductoForm, CategoriaForm, UsuarioForm, ClienteForm, VentaForm
from Conexion.conexion import get_db_connection
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mi_clave_secreta'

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
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DATABASE'] = 'tienda_tech'

# --- Login Manager ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- Función para cargar el usuario actual ---
@login_manager.user_loader
def load_user(user_id):
    return Usuario.obtener_objeto_por_id(user_id)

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
        usuario = Usuario.obtener_por_email(email)
        if usuario and usuario.validar_password(password):
            login_user(usuario)   # ahora usamos Flask-Login
            flash('Login exitoso','success')
            return redirect(url_for('panel'))
        else:
            flash('Credenciales incorrectas','danger')
    return render_template('login.html')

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
    productos = Producto.obtener_todos()
    return render_template('productos.html', productos=productos)

@app.route('/productos/nuevo', methods=['GET','POST'])
@login_required
def producto_nuevo():
    form = ProductoForm()
    form.id_categoria.choices = cargar_categorias()
    if form.validate_on_submit():
        Producto.insertar(
            form.nombre.data,
            form.descripcion.data,
            form.cantidad.data,
            form.precio.data,
            form.id_categoria.data
        )
        flash('Producto agregado','success')
        return redirect(url_for('productos_listar'))
    return render_template('producto_form.html', form=form, accion="nuevo")

@app.route('/productos/editar/<int:id_producto>', methods=['GET','POST'])
@login_required
def producto_editar(id_producto):
    producto = Producto.obtener_por_id(id_producto)
    form = ProductoForm(data=producto)
    form.id_categoria.choices = cargar_categorias()
    if form.validate_on_submit():
        Producto.actualizar(
            id_producto,
            form.nombre.data,
            form.descripcion.data,
            form.cantidad.data,
            form.precio.data,
            form.id_categoria.data
        )
        flash('Producto actualizado','success')
        return redirect(url_for('productos_listar'))
    return render_template('producto_form.html', form=form, producto=producto, accion="editar")

@app.route('/productos/eliminar/<int:id_producto>')
@login_required
def producto_eliminar(id_producto):
    Producto.eliminar(id_producto)
    flash('Producto eliminado','info')
    return redirect(url_for('productos_listar'))

# --- CRUD Categorías ---
@app.route('/categorias')
@login_required
def categorias_listar():
    categorias = Categoria.obtener_todas()
    return render_template('categorias.html', categorias=categorias)

@app.route('/categorias/nuevo', methods=['GET','POST'])
@login_required
def categoria_nueva():
    form = CategoriaForm()
    if form.validate_on_submit():
        Categoria.insertar(form.nombre.data, form.marca.data)
        flash('Categoría agregada','success')
        return redirect(url_for('categorias_listar'))
    return render_template('categoria_form.html', form=form, accion="nuevo")

@app.route('/categorias/editar/<int:id_categoria>', methods=['GET','POST'])
@login_required
def categoria_editar(id_categoria):
    categoria = Categoria.obtener_por_id(id_categoria)
    form = CategoriaForm(data=categoria)
    if form.validate_on_submit():
        Categoria.actualizar(id_categoria, form.nombre.data, form.marca.data)
        flash('Categoría actualizada','success')
        return redirect(url_for('categorias_listar'))
    return render_template('categoria_form.html', form=form, categoria=categoria, accion="editar")

@app.route('/categorias/eliminar/<int:id_categoria>')
@login_required
def categoria_eliminar(id_categoria):
    Categoria.eliminar(id_categoria)
    flash('Categoría eliminada','info')
    return redirect(url_for('categorias_listar'))

# --- CRUD Clientes ---
@app.route('/clientes')
@login_required
def clientes_listar():
    clientes = Cliente.obtener_todos()
    return render_template('clientes.html', clientes=clientes)

@app.route('/clientes/nuevo', methods=['GET','POST'])
@login_required
def cliente_nuevo():
    form = ClienteForm()
    if form.validate_on_submit():
        Cliente.insertar(
            form.nombre.data,
            form.cedula.data,
            form.telefono.data,
            form.email.data,
            form.direccion.data
        )
        flash('Cliente agregado','success')
        return redirect(url_for('clientes_listar'))
    return render_template('cliente_form.html', form=form, accion="nuevo")

@app.route('/clientes/editar/<int:id_cliente>', methods=['GET','POST'])
@login_required
def cliente_editar(id_cliente):
    cliente = Cliente.obtener_por_id(id_cliente)
    form = ClienteForm(data=cliente)
    if form.validate_on_submit():
        Cliente.actualizar(
            id_cliente,
            form.nombre.data,
            form.cedula.data,
            form.telefono.data,
            form.email.data,
            form.direccion.data
        )
        flash('Cliente actualizado','success')
        return redirect(url_for('clientes_listar'))
    return render_template('cliente_form.html', form=form, cliente=cliente, accion="editar")

@app.route('/clientes/eliminar/<int:id_cliente>')
@login_required
def cliente_eliminar(id_cliente):
    Cliente.eliminar(id_cliente)
    flash('Cliente eliminado','info')
    return redirect(url_for('clientes_listar'))

# --- CRUD Ventas ---
@app.route('/ventas')
@login_required
def ventas_listar():
    ventas = Venta.obtener_todas()
    return render_template('ventas.html', ventas=ventas)

@app.route('/ventas/nuevo', methods=['GET','POST'])
@login_required
def venta_nueva():
    form = VentaForm()
    form.id_cliente.choices = cargar_clientes()
    if form.validate_on_submit():
        Venta.insertar(
            form.id_cliente.data,
            form.fecha.data,
            form.total.data,
            form.estado.data
        )
        flash('Venta registrada','success')
        return redirect(url_for('ventas_listar'))
    return render_template('venta_form.html', form=form, accion="nuevo")

@app.route('/ventas/editar/<int:id_venta>', methods=['GET','POST'])
@login_required
def venta_editar(id_venta):
    venta = Venta.obtener_por_id(id_venta)
    form = VentaForm(data=venta)
    form.id_cliente.choices = cargar_clientes()
    if form.validate_on_submit():
        Venta.actualizar(
            id_venta,
            form.id_cliente.data,
            form.fecha.data,
            form.total.data,
            form.estado.data
        )
        flash('Venta actualizada','success')
        return redirect(url_for('ventas_listar'))
    return render_template('venta_form.html', form=form, venta=venta, accion="editar")

@app.route('/ventas/eliminar/<int:id_venta>')
@login_required
def venta_eliminar(id_venta):
    Venta.eliminar(id_venta)
    flash('Venta eliminada','info')
    return redirect(url_for('ventas_listar'))

# --- CRUD Usuarios ---
@app.route('/usuarios')
@login_required
def usuarios_listar():
    usuarios = Usuario.obtener_todos()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/usuarios/nuevo', methods=['GET','POST'])
@login_required
def usuario_nuevo():
    form = UsuarioForm()
    if form.validate_on_submit():
        Usuario.insertar(form.nombre.data, form.email.data, form.password.data)
        flash('Usuario agregado','success')
        return redirect(url_for('usuarios_listar'))
    return render_template('usuario_form.html', form=form, accion="nuevo")

@app.route('/usuarios/editar/<int:id_usuario>', methods=['GET','POST'])
@login_required
def usuario_editar(id_usuario):
    usuario = Usuario.obtener_por_id(id_usuario)  # dict
    form = UsuarioForm(data={'nombre': usuario['nombre'], 'email': usuario['email']})
    
    if form.validate_on_submit():
        if form.password.data:  # si el campo password no está vacío
            Usuario.actualizar_con_password(
                id_usuario,
                form.nombre.data,
                form.email.data,
                form.password.data
            )
        else:  # si no se cambia la contraseña
            Usuario.actualizar(
                id_usuario,
                form.nombre.data,
                form.email.data
            )
        flash('Usuario actualizado','success')
        return redirect(url_for('usuarios_listar'))
    
    return render_template('usuario_form.html', form=form, usuario=usuario, accion="editar")

@app.route('/usuarios/eliminar/<int:id_usuario>')
@login_required
def usuario_eliminar(id_usuario):
    Usuario.eliminar(id_usuario)
    flash('Usuario eliminado','info')
    return redirect(url_for('usuarios_listar'))

# --- Punto de entrada ---
if __name__ == '__main__':
    app.run(debug=True)

import os
from flask import Flask, render_template, redirect, url_for, flash, request
from sqlalchemy.exc import IntegrityError
from forms import ProductoForm, UsuarioForm, ClienteForm, CategoriaForm, VentaForm

# Importar Inventario y repositorio desde models.py (colecciones + SQLite)
from models import Producto, ProductoRepository, Inventario

# Importar la extensión db
from extensions import db

# Importar los modelos ORM desde la carpeta orm_models
from orm_models import User, ProductoORM, Cliente, Categoria, Venta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'clave-segura'

# Configuración de la base de datos SQLite para SQLAlchemy
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "instance", "inventario.db")
os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar SQLAlchemy con la app
db.init_app(app)

# Inicializar repositorio e inventario (colecciones + SQLite)
repo = ProductoRepository()
inventario = Inventario(repo)

@app.route("/")
def index():
    return render_template("index.html")

# ===============================
# PRODUCTOS CRUD (Inventario + SQLite)
# ===============================
@app.route("/productos", methods=["GET"])
def productos_lista():
    search = request.args.get("search")
    if search:
        productos = inventario.buscar_por_nombre(search)
    else:
        productos = inventario.listar_todos()
    return render_template("productos/lista.html", productos=productos, search=search)

@app.route("/productos/formulario", defaults={"id": None}, methods=["GET", "POST"])
@app.route("/productos/formulario/<int:id>", methods=["GET", "POST"])
def productos_formulario(id):
    producto = repo.obtener(id) if id else None
    form = ProductoForm(obj=producto)

    if form.validate_on_submit():
        if producto:
            producto.nombre = form.nombre.data
            producto.cantidad = form.cantidad.data
            producto.precio = form.precio.data
            try:
                inventario.actualizar_producto(producto)
                flash("Producto actualizado con éxito!", "success")
                return redirect(url_for("productos_lista"))
            except Exception as e:
                flash(str(e), "danger")
        else:
            nuevo = Producto(
                id=len(inventario._items)+1,
                nombre=form.nombre.data,
                cantidad=form.cantidad.data,
                precio=form.precio.data
            )
            try:
                inventario.agregar_producto(nuevo)
                flash("Producto creado con éxito!", "success")
                return redirect(url_for("productos_lista"))
            except Exception as e:
                flash(str(e), "danger")

    return render_template("productos/formulario.html", form=form, producto=producto)

@app.route("/productos/delete/<int:id>", methods=["POST"])
def productos_delete(id):
    try:
        inventario.eliminar_producto(id)
        flash("Producto eliminado con éxito!", "danger")
    except Exception as e:
        flash(str(e), "danger")
    return redirect(url_for("productos_lista"))

# ===============================
# USUARIOS CRUD (ORM SQLAlchemy)
# ===============================
@app.route("/usuarios")
def usuarios_lista():
    search = request.args.get("search")
    if search:
        usuarios = User.query.filter(User.nombre.like(f"%{search}%")).all()
    else:
        usuarios = User.query.all()
    return render_template("usuarios/lista.html", usuarios=usuarios, search=search)

@app.route("/usuarios/formulario", defaults={"id": None}, methods=["GET", "POST"])
@app.route("/usuarios/formulario/<int:id>", methods=["GET", "POST"])
def usuarios_formulario(id):
    usuario = db.session.get(User, id) if id else None  # ✅ evita warning de Query.get
    form = UsuarioForm(obj=usuario)  # ✅ rellena campos en edición
    form._obj = usuario              # ✅ se guarda el objeto para validación de email

    if form.validate_on_submit():
        if usuario:
            usuario.nombre = form.nombre.data
            usuario.email = form.email.data
            usuario.telefono = form.telefono.data
            mensaje = "Usuario actualizado con éxito!"
        else:
            usuario = User(
                nombre=form.nombre.data,
                email=form.email.data,
                telefono=form.telefono.data
            )
            db.session.add(usuario)
            mensaje = "Usuario creado con éxito!"

        try:
            db.session.commit()
            flash(mensaje, "success")
            return redirect(url_for("usuarios_lista"))
        except IntegrityError:
            db.session.rollback()
            flash("El correo electrónico ya está registrado. Usa otro diferente.", "danger")
        except Exception:
            db.session.rollback()
            flash("Ocurrió un error inesperado. Intenta nuevamente.", "danger")

    return render_template("usuarios/formulario.html", form=form, usuario=usuario)

@app.route("/usuarios/delete/<int:id>", methods=["POST"])
def usuarios_delete(id):
    usuario = User.query.get_or_404(id)
    db.session.delete(usuario)
    db.session.commit()
    flash("Usuario eliminado con éxito!", "danger")
    return redirect(url_for("usuarios_lista"))

# ===============================
# CLIENTES, CATEGORÍAS, VENTAS (ORM SQLAlchemy)
# ===============================
# Aquí puedes replicar la misma estructura CRUD que en usuarios,
# usando Cliente, Categoria y Venta desde orm_models y sus formularios.

if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # Crear las tablas ORM si no existen
    app.run(debug=True)

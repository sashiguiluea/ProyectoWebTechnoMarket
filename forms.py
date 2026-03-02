from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, IntegerField, FloatField
from wtforms.validators import DataRequired, Email, Length, ValidationError
from orm_models import User, Cliente, Categoria

# ===============================
# FORMULARIO DE PRODUCTOS (Inventario)
# ===============================
class ProductoForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(min=3, max=100)])
    cantidad = IntegerField("Cantidad", validators=[DataRequired()])
    precio = FloatField("Precio", validators=[DataRequired()])
    submit = SubmitField("Guardar")

# ===============================
# FORMULARIO DE USUARIOS (ORM SQLAlchemy)
# ===============================
class UsuarioForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    telefono = StringField("Teléfono")
    submit = SubmitField("Guardar")

    def validate_email(self, field):
        existing = User.query.filter_by(email=field.data).first()
        # ✅ validación: si existe otro usuario con el mismo email y no es el que estamos editando
        if existing and (not getattr(self, "_obj", None) or existing.id != self._obj.id):
            raise ValidationError("Este correo electrónico ya está registrado.")

# ===============================
# FORMULARIO DE CLIENTES (ORM SQLAlchemy)
# ===============================
class ClienteForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(min=3, max=100)])
    direccion = StringField("Dirección", validators=[Length(max=200)])
    telefono = StringField("Teléfono")
    submit = SubmitField("Guardar")

    def validate_nombre(self, field):
        existing = Cliente.query.filter_by(nombre=field.data).first()
        if existing:
            raise ValidationError("Este cliente ya está registrado.")

# ===============================
# FORMULARIO DE CATEGORÍAS (ORM SQLAlchemy)
# ===============================
class CategoriaForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(min=3, max=100)])
    submit = SubmitField("Guardar")

    def validate_nombre(self, field):
        existing = Categoria.query.filter_by(nombre=field.data).first()
        if existing:
            raise ValidationError("Esta categoría ya existe.")

# ===============================
# FORMULARIO DE VENTAS (ORM SQLAlchemy)
# ===============================
class VentaForm(FlaskForm):
    producto_id = IntegerField("ID Producto", validators=[DataRequired()])
    cantidad = IntegerField("Cantidad", validators=[DataRequired()])
    total = FloatField("Total", validators=[DataRequired()])
    submit = SubmitField("Guardar")

from flask_wtf import FlaskForm
from wtforms import DateField, StringField, DecimalField, SubmitField, IntegerField, SelectField, PasswordField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

class ProductoForm(FlaskForm):
    nombre = StringField('Nombre del producto', validators=[DataRequired(), Length(min=2, max=200)])
    descripcion = StringField('Descripción del producto', validators=[DataRequired(), Length(min=2, max=500)])
    cantidad = IntegerField('Cantidad disponible', validators=[DataRequired(), NumberRange(min=0)])
    precio = DecimalField('Precio del producto', validators=[DataRequired(), NumberRange(min=0.00)], places=2)
    id_categoria = SelectField('Categoría', coerce=int, validators=[DataRequired()])  # combobox
    submit = SubmitField('Guardar Producto')

class CategoriaForm(FlaskForm):
    nombre = StringField('Nombre de la categoría', validators=[DataRequired(), Length(min=2, max=100)])
    marca = StringField('Marca', validators=[Length(max=100)])
    submit = SubmitField('Guardar Categoría')

'''class UsuarioForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired()])
    password = StringField('Contraseña', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Guardar Usuario')'''
    
class UsuarioForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[Optional()])  # ← vacío por defecto
    submit = SubmitField('Guardar')

class ClienteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    cedula = StringField('Cédula', validators=[DataRequired(), Length(min=10, max=10)])
    telefono = StringField('Teléfono', validators=[Length(max=20)])
    email = StringField('Email', validators=[Length(max=100)])
    direccion = StringField('Dirección', validators=[Length(max=200)])
    submit = SubmitField('Guardar Cliente')
    
class VentaForm(FlaskForm):
    id_cliente = SelectField('Cliente', coerce=int, validators=[DataRequired()])
    fecha = DateField('Fecha', validators=[DataRequired()])
    total = DecimalField('Total', validators=[DataRequired()])
    estado = StringField('Estado', validators=[Length(max=20)])
    submit = SubmitField('Guardar Venta')


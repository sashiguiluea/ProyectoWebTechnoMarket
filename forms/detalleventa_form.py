from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired

class DetalleVentaForm(FlaskForm):
    id_producto = SelectField('Producto', coerce=int, validators=[DataRequired()])
    cantidad = IntegerField('Cantidad', validators=[DataRequired()])
    precio_unitario = DecimalField('Precio Unitario', validators=[DataRequired()])
    submit = SubmitField('Agregar Producto')
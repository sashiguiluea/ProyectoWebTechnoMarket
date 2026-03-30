from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange

class ProductoForm(FlaskForm):
    nombre = StringField('Nombre del producto', validators=[DataRequired(), Length(min=2, max=200)])
    descripcion = StringField('Descripción del producto', validators=[DataRequired(), Length(min=2, max=500)])
    cantidad = IntegerField('Cantidad disponible', validators=[DataRequired(), NumberRange(min=0)])
    precio = DecimalField('Precio del producto', validators=[DataRequired(), NumberRange(min=0.00)], places=2)
    id_categoria = SelectField('Categoría', coerce=int, validators=[DataRequired()])  # combobox
    submit = SubmitField('Guardar Producto')
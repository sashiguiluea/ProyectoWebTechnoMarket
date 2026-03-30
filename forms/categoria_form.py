from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length

class CategoriaForm(FlaskForm):
    nombre = StringField('Nombre de la categoría', validators=[DataRequired(), Length(min=2, max=100)])
    marca = StringField('Marca', validators=[Length(max=100)])
    submit = SubmitField('Guardar Categoría')
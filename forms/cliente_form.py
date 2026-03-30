from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length

class ClienteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)])
    cedula = StringField('Cédula', validators=[DataRequired(), Length(min=10, max=10)])
    telefono = StringField('Teléfono', validators=[Length(max=20)])
    email = StringField('Email', validators=[Length(max=100)])
    direccion = StringField('Dirección', validators=[Length(max=200)])
    submit = SubmitField('Guardar Cliente')
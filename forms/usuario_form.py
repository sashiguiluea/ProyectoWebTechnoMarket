from flask_wtf import FlaskForm
from wtforms import DateField, StringField, DecimalField, SubmitField, IntegerField, SelectField, PasswordField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

class UsuarioForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[Optional()])  # ← vacío por defecto
    submit = SubmitField('Guardar')
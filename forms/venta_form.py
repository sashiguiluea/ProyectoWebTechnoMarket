from flask_wtf import FlaskForm
from wtforms import DateField, HiddenField, StringField, DecimalField, SubmitField, IntegerField, SelectField, PasswordField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

class VentaForm(FlaskForm):
    id_cliente = SelectField("Cliente", validators=[DataRequired()], coerce=int)
    fecha = DateField("Fecha", validators=[DataRequired()])
    estado = SelectField("Estado", choices=[("Pendiente","Pendiente"),("Pagada","Pagada")], validators=[DataRequired()])
    total = HiddenField("Total")  # 👈 para recibir el total calculado
    submit = SubmitField("Registrar Venta")
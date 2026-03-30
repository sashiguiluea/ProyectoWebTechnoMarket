from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import UserMixin
# El modelo de Usuario se encarga de manejar la autenticación y gestión de usuarios en el sistema. Proporciona métodos para obtener usuarios por email, validar contraseñas, y realizar operaciones CRUD sobre los usuarios.
class Usuario(UserMixin):
    def __init__(self, id_usuario=None, nombre='', email='', password=''):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.email = email
        self.password = password

    # Flask-Login requiere que el modelo de usuario tenga un método get_id() que devuelva un identificador único para el usuario. En este caso, se utiliza el id_usuario como identificador.
    def get_id(self):
        return str(self.id_usuario)
    
    def validar_password(self, password):
        return check_password_hash(self.password, password)
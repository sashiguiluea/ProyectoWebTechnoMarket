from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Importa todos los modelos
from .usuario import User
from .producto import Producto
from .cliente import Cliente
from .categoria import Categoria
from .venta import Venta
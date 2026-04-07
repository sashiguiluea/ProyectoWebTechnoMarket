import os
from dotenv import load_dotenv

load_dotenv()   # Solo útil en desarrollo local

class Config:
    MYSQL_HOST = os.getenv('MYSQL_HOST')
    MYSQL_PORT = os.getenv('MYSQL_PORT', '16789')      # este puede quedarse con default
    MYSQL_USER = os.getenv('MYSQL_USER')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')
    MYSQL_DATABASE = os.getenv('MYSQL_DB')             # o 'MYSQL_DATABASE'

    SECRET_KEY = os.getenv('SECRET_KEY')

    DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')

    # Opcional: validación básica
    @classmethod
    def check_required_vars(cls):
        required = ['MYSQL_HOST', 'MYSQL_USER', 'MYSQL_PASSWORD', 'MYSQL_DATABASE', 'SECRET_KEY']
        missing = [var for var in required if not os.getenv(var)]
        if missing:
            raise ValueError(f"Faltan variables de entorno requeridas: {missing}")
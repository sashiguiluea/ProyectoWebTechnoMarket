import mysql.connector
from flask import current_app

def get_db_connection():
    try:
        return mysql.connector.connect(
            host=current_app.config['MYSQL_HOST'],
            user=current_app.config['MYSQL_USER'],
            password=current_app.config['MYSQL_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE'],
            port=int(current_app.config.get('MYSQL_PORT', 3306)),
            # Opcionales útiles:
            # charset='utf8mb4',
            # collation='utf8mb4_unicode_ci',
            # autocommit=False,
        )
    except mysql.connector.Error as err:
        current_app.logger.error(f"Error conectando a MySQL: {err}")
        raise
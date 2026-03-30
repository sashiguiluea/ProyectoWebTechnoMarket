from Conexion.conexion import get_db_connection
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import UserMixin
from models.usuario import Usuario

# Para Flask-Login (devuelve objeto Usuario)
def obtener_objeto_por_id(id_usuario):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE id_usuario=%s", (id_usuario,))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    if usuario:
        return Usuario(usuario['id_usuario'], usuario['nombre'], usuario['email'], usuario['password'])
    return None

# Para CRUD y formularios (devuelve dict)
def obtener_por_id(id_usuario):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE id_usuario=%s", (id_usuario,))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    return usuario

def obtener_por_email(email):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE email=%s", (email,))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    if usuario:
        return Usuario(usuario['id_usuario'], usuario['nombre'], usuario['email'], usuario['password'])
    return None

def validar_password(self, password):
    return check_password_hash(self.password, password)

def obtener_todos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return usuarios

def insertar(nombre, email, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    cursor.execute("INSERT INTO usuarios (nombre, email, password) VALUES (%s, %s, %s)", (nombre, email, password_hash))
    conn.commit()
    cursor.close()
    conn.close()

def actualizar(id_usuario, nombre, email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET nombre=%s, email=%s WHERE id_usuario=%s",
                (nombre, email, id_usuario))
    conn.commit()
    cursor.close()
    conn.close()

def actualizar_con_password(id_usuario, nombre, email, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    cursor.execute("UPDATE usuarios SET nombre=%s, email=%s, password=%s WHERE id_usuario=%s",
                (nombre, email, password_hash, id_usuario))
    conn.commit()
    cursor.close()
    conn.close()

def eliminar(id_usuario):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id_usuario=%s", (id_usuario,))
    conn.commit()
    cursor.close()
    conn.close()

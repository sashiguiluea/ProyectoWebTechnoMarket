from flask import request

from Conexion.conexion import get_db_connection

def obtener_todos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    #cursor.execute("SELECT * FROM clientes")
    busqueda = request.args.get("busqueda", "").strip()
    if busqueda:
        query = "SELECT * FROM clientes WHERE nombre LIKE %s OR email LIKE %s"
        valores = (f"{busqueda}%", f"{busqueda}%")
    else:
        query = "SELECT * FROM clientes"
        valores = ()
    cursor.execute(query, valores)
    clientes = cursor.fetchall()
    cursor.close()
    conn.close()
    return clientes

def obtener_todas(page=1, per_page=10):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    busqueda = request.args.get("busqueda", "").strip()
    offset = (page - 1) * per_page

    if busqueda:
        # Consulta con filtro y paginación
        query = """
            SELECT * 
            FROM clientes 
            WHERE nombre LIKE %s OR email LIKE %s 
            LIMIT %s OFFSET %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%", per_page, offset)
        cursor.execute(query, valores)
        clientes = cursor.fetchall()

        # Consulta para contar total de registros filtrados
        cursor.execute("SELECT COUNT(*) AS total FROM clientes WHERE nombre LIKE %s OR email LIKE %s",
                       (f"%{busqueda}%", f"%{busqueda}%"))
        total = cursor.fetchone()["total"]

    else:
        # Consulta sin filtro
        query = "SELECT * FROM clientes LIMIT %s OFFSET %s"
        valores = (per_page, offset)
        cursor.execute(query, valores)
        clientes = cursor.fetchall()

        # Total sin filtro
        cursor.execute("SELECT COUNT(*) AS total FROM clientes")
        total = cursor.fetchone()["total"]

    cursor.close()
    conn.close()

    total_pages = (total + per_page - 1) // per_page
    return clientes, total_pages

def obtener_por_id(id_cliente):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clientes WHERE id_cliente=%s", (id_cliente,))
    cliente = cursor.fetchone()
    cursor.close()
    conn.close()
    return cliente

def insertar(nombre, cedula, telefono, email, direccion):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clientes (nombre, cedula, telefono, email, direccion) VALUES (%s, %s, %s, %s, %s)",
        (nombre, cedula, telefono, email, direccion)
    )
    conn.commit()
    cursor.close()
    conn.close()

def actualizar(id_cliente, nombre, cedula, telefono, email, direccion):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE clientes SET nombre=%s, cedula=%s, telefono=%s, email=%s, direccion=%s WHERE id_cliente=%s",
        (nombre, cedula, telefono, email, direccion, id_cliente)
    )
    conn.commit()
    cursor.close()
    conn.close()

def eliminar(id_cliente):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verificar si el cliente tiene ventas asociadas
    cursor.execute("SELECT COUNT(*) AS total FROM ventas WHERE id_cliente=%s", (id_cliente,))
    total = cursor.fetchone()["total"]

    if total > 0:
        cursor.close()
        conn.close()
        return False  # No se puede eliminar

    cursor.execute("DELETE FROM clientes WHERE id_cliente=%s", (id_cliente,))
    conn.commit()
    cursor.close()
    conn.close()
    return True
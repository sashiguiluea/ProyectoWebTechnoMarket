from flask import request
from Conexion.conexion import get_db_connection

def obtener_todas(page=1, per_page=10):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    busqueda = request.args.get("busqueda", "").strip()
    offset = (page - 1) * per_page

    if busqueda:
        # Consulta con filtro y paginación
        query = """
            SELECT * 
            FROM categorias 
            WHERE nombre LIKE %s OR marca LIKE %s 
            LIMIT %s OFFSET %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%", per_page, offset)
        cursor.execute(query, valores)
        categorias = cursor.fetchall()

        # Consulta para contar total de registros filtrados
        cursor.execute("SELECT COUNT(*) AS total FROM categorias WHERE nombre LIKE %s OR marca LIKE %s",
                       (f"%{busqueda}%", f"%{busqueda}%"))
        total = cursor.fetchone()["total"]

    else:
        # Consulta sin filtro
        query = "SELECT * FROM categorias LIMIT %s OFFSET %s"
        valores = (per_page, offset)
        cursor.execute(query, valores)
        categorias = cursor.fetchall()

        # Total sin filtro
        cursor.execute("SELECT COUNT(*) AS total FROM categorias")
        total = cursor.fetchone()["total"]

    cursor.close()
    conn.close()

    total_pages = (total + per_page - 1) // per_page
    return categorias, total_pages

def obtener_todas_sin_paginacion():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    busqueda = request.args.get("busqueda", "").strip()
    if busqueda:
        query = "SELECT * FROM categorias WHERE nombre LIKE %s OR marca LIKE %s"
        valores = (f"%{busqueda}%", f"%{busqueda}%")
    else:
        query = "SELECT * FROM categorias"
        valores = ()

    cursor.execute(query, valores)
    categorias = cursor.fetchall()

    cursor.close()
    conn.close()
    return categorias

def obtener_por_id(id_categoria):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM categorias WHERE id_categoria=%s", (id_categoria,))
    categoria = cursor.fetchone()
    cursor.close()
    conn.close()
    return categoria

def insertar(nombre, marca):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO categorias (nombre, marca) VALUES (%s, %s)", (nombre, marca))
    conn.commit()
    cursor.close()
    conn.close()

def actualizar(id_categoria, nombre, marca):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE categorias SET nombre=%s, marca=%s WHERE id_categoria=%s", (nombre, marca, id_categoria))
    conn.commit()
    cursor.close()
    conn.close()

def eliminar(id_categoria):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verificar si hay productos asociados
    cursor.execute("SELECT COUNT(*) AS total FROM productos WHERE id_categoria=%s", (id_categoria,))
    total = cursor.fetchone()["total"]

    if total > 0:
        cursor.close()
        conn.close()
        return False  # No se puede eliminar

    cursor.execute("DELETE FROM categorias WHERE id_categoria=%s", (id_categoria,))
    conn.commit()
    cursor.close()
    conn.close()
    return True
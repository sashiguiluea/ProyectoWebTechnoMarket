from flask import request

from Conexion.conexion import get_db_connection

def obtener_todos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    #cursor.execute("SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria")
    busqueda = request.args.get("busqueda", "").strip()
    if busqueda:
        query = "SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria WHERE p.nombre LIKE %s OR p.descripcion LIKE %s"
        valores = (f"{busqueda}%", f"{busqueda}%")
    else:
        query = "SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria"
        valores = ()
    cursor.execute(query, valores)
    productos = cursor.fetchall()
    cursor.close()
    conn.close()
    return productos

def obtener_todas(page=1, per_page=4):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    busqueda = request.args.get("busqueda", "").strip()
    offset = (page - 1) * per_page

    if busqueda:
        # Consulta con filtro y paginación
        query = """
            SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria
            WHERE p.nombre LIKE %s OR p.descripcion LIKE %s
            LIMIT %s OFFSET %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%", per_page, offset)
        cursor.execute(query, valores)
        categorias = cursor.fetchall()

        # Consulta para contar total de registros filtrados
        cursor.execute(" SELECT COUNT(*) AS total FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria WHERE p.nombre LIKE %s OR p.descripcion LIKE %s",
                       (f"%{busqueda}%", f"%{busqueda}%"))
        total = cursor.fetchone()["total"]

    else:
        # Consulta sin filtro
        query = "SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria LIMIT %s OFFSET %s"
        valores = (per_page, offset)
        cursor.execute(query, valores)
        categorias = cursor.fetchall()

        # Total sin filtro
        cursor.execute("SELECT COUNT(*) AS total FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria")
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
        query = "SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria WHERE p.nombre LIKE %s OR p.descripcion LIKE %s"
        valores = (f"%{busqueda}%", f"%{busqueda}%")
    else:
        query = "SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria"
        valores = ()

    cursor.execute(query, valores)
    productos = cursor.fetchall()

    cursor.close()
    conn.close()
    return productos

def insertar(nombre, descripcion, cantidad, precio, id_categoria):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO productos (nombre, descripcion, cantidad, precio, id_categoria) VALUES (%s,%s,%s,%s,%s)",
                    (nombre, descripcion, cantidad, precio, id_categoria))
    conn.commit()
    cursor.close()
    conn.close()

def obtener_por_id(id_producto):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos WHERE id_producto=%s", (id_producto,))
    producto = cursor.fetchone()
    cursor.close()
    conn.close()
    return producto

def actualizar(id_producto, nombre, descripcion, cantidad, precio, id_categoria):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE productos SET nombre=%s, descripcion=%s, cantidad=%s, precio=%s, id_categoria=%s WHERE id_producto=%s",
                    (nombre, descripcion, cantidad, precio, id_categoria, id_producto))
    conn.commit()
    cursor.close()
    conn.close()


def eliminar(id_producto):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verificar si el producto está en detalle_venta
    cursor.execute("SELECT COUNT(*) AS total FROM detalle_venta WHERE id_producto=%s", (id_producto,))
    total = cursor.fetchone()["total"]

    if total > 0:
        cursor.close()
        conn.close()
        return False  # No se puede eliminar

    cursor.execute("DELETE FROM productos WHERE id_producto=%s", (id_producto,))
    conn.commit()
    cursor.close()
    conn.close()
    return True
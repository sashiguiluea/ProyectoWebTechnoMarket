from flask import request
from Conexion.conexion import get_db_connection

# Función con búsqueda de ventas sin paginación
def obtener_todas():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    busqueda = request.args.get("busqueda", "").strip()
    if busqueda:
        query = """
            SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente
            WHERE c.nombre LIKE %s OR v.fecha LIKE %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%")
        cursor.execute(query, valores)
    else:
        query = "SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente"
        valores = ()
    cursor.execute(query, valores)
    ventas = cursor.fetchall()
    cursor.close()
    conn.close()
    return ventas

# Función con búsqueda de ventas sin paginación
def obtener_todas_sin_paginacion():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    busqueda = request.args.get("busqueda", "").strip()
    if busqueda:
        query = """
            SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente
            WHERE c.nombre LIKE %s OR v.fecha LIKE %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%")
        cursor.execute(query, valores)
    else:
        query = "SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente"
        valores = ()
    cursor.execute(query, valores)
    ventas = cursor.fetchall()
    cursor.close()
    conn.close()
    return ventas

# Función con paginación y búsqueda de ventas
def obtener_todas(page=1, per_page=4):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    busqueda = request.args.get("busqueda", "").strip()
    offset = (page - 1) * per_page

    if busqueda:
        # Consulta con filtro y paginación
        query = """
            SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente
            WHERE c.nombre LIKE %s OR v.fecha LIKE %s
            LIMIT %s OFFSET %s
        """
        valores = (f"%{busqueda}%", f"%{busqueda}%", per_page, offset)
        cursor.execute(query, valores)
        ventas = cursor.fetchall()

        # Consulta para contar total de registros filtrados
        cursor.execute(" SELECT COUNT(*) AS total FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente WHERE c.nombre LIKE %s OR v.fecha LIKE %s",
                       (f"%{busqueda}%", f"%{busqueda}%"))
        total = cursor.fetchone()["total"]

    else:
        # Consulta sin filtro
        query = "SELECT v.*, c.nombre AS cliente FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente LIMIT %s OFFSET %s"
        valores = (per_page, offset)
        cursor.execute(query, valores)
        ventas = cursor.fetchall()

        # Total sin filtro
        cursor.execute("SELECT COUNT(*) AS total FROM ventas v JOIN clientes c ON v.id_cliente=c.id_cliente")
        total = cursor.fetchone()["total"]

    cursor.close()
    conn.close()

    total_pages = (total + per_page - 1) // per_page
    return ventas, total_pages

def obtener_por_id(id_venta):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ventas WHERE id_venta=%s", (id_venta,))
    venta = cursor.fetchone()
    cursor.close()
    conn.close()
    return venta

def insertar(id_cliente, fecha, total, estado):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ventas (id_cliente, fecha, total, estado) VALUES (%s, %s, %s, %s)",
        (id_cliente, fecha, total, estado)
    )
    conn.commit()
    cursor.close()
    conn.close()

def actualizar(id_venta, id_cliente, fecha, total, estado):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE ventas SET id_cliente=%s, fecha=%s, total=%s, estado=%s WHERE id_venta=%s",
        (id_cliente, fecha, total, estado, id_venta)
    )
    conn.commit()
    cursor.close()
    conn.close()

def eliminar(id_venta):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ventas WHERE id_venta=%s", (id_venta,))
    conn.commit()
    cursor.close()
    conn.close()
    
def recalcular_total(id_venta):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(subtotal) FROM detalle_venta WHERE id_venta=%s", (id_venta,))
    total = cursor.fetchone()[0] or 0
    cursor.execute("UPDATE ventas SET total=%s WHERE id_venta=%s", (total, id_venta))
    conn.commit()
    cursor.close()
    conn.close()



# Función para insertar venta con detalles y recalcular total

def insertar_con_detalles(id_cliente, fecha, estado, productos_ids, cantidades):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Insertar cabecera
    cursor.execute(
        "INSERT INTO ventas (id_cliente, fecha, total, estado) VALUES (%s, %s, %s, %s)",
        (id_cliente, fecha, 0, estado)
    )
    id_venta = cursor.lastrowid

    # Insertar detalles
    for pid, cant in zip(productos_ids, cantidades):
        cursor.execute("SELECT precio FROM productos WHERE id_producto=%s", (pid,))
        precio = cursor.fetchone()[0] or 0
        subtotal = precio * int(cant)

        cursor.execute("""
            INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unit, subtotal)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_venta, pid, cant, precio, subtotal))

    # Recalcular total
    cursor.execute("SELECT SUM(subtotal) FROM detalle_venta WHERE id_venta=%s", (id_venta,))
    total = cursor.fetchone()[0] or 0
    cursor.execute("UPDATE ventas SET total=%s WHERE id_venta=%s", (total, id_venta))

    conn.commit()
    cursor.close()
    conn.close()
    return id_venta

def obtener_detalles(id_venta):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT dv.id_detalle, dv.id_producto, dv.cantidad, dv.subtotal,
               p.nombre, p.precio, p.cantidad AS stock
        FROM detalle_venta dv
        JOIN productos p ON dv.id_producto = p.id_producto
        WHERE dv.id_venta = %s
    """, (id_venta,))
    detalles = cursor.fetchall()
    cursor.close()
    conn.close()
    return detalles

def actualizar_con_detalles(id_venta, id_cliente, fecha, estado, productos_ids, cantidades):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Actualizar cabecera
    cursor.execute(
        "UPDATE ventas SET id_cliente=%s, fecha=%s, estado=%s WHERE id_venta=%s",
        (id_cliente, fecha, estado, id_venta)
    )

    # Eliminar detalles anteriores
    cursor.execute("DELETE FROM detalle_venta WHERE id_venta=%s", (id_venta,))

    # Insertar nuevos detalles
    for pid, cant in zip(productos_ids, cantidades):
        cursor.execute("SELECT precio FROM productos WHERE id_producto=%s", (pid,))
        precio = cursor.fetchone()[0] or 0
        subtotal = precio * int(cant)

        cursor.execute("""
            INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario, subtotal)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_venta, pid, cant, precio, subtotal))

    # Recalcular total
    cursor.execute("SELECT SUM(subtotal) FROM detalle_venta WHERE id_venta=%s", (id_venta,))
    total = cursor.fetchone()[0] or 0
    cursor.execute("UPDATE ventas SET total=%s WHERE id_venta=%s", (total, id_venta))

    conn.commit()
    cursor.close()
    conn.close()

    
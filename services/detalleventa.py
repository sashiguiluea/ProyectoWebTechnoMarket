from Conexion.conexion import get_db_connection
from models.venta import Venta

'''@staticmethod
def insertar(id_venta, id_producto, cantidad, precio_unitario):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
        (id_venta, id_producto, cantidad, precio_unitario, cantidad * precio_unitario)
    )
    conn.commit()
    cursor.close()
    conn.close() '''
    
def insertar(id_venta, id_producto, cantidad, precio_unitario):
    conn = get_db_connection()
    cursor = conn.cursor()
    subtotal = cantidad * precio_unitario
    cursor.execute(
        "INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
        (id_venta, id_producto, cantidad, precio_unitario, subtotal)
    )
    conn.commit()
    cursor.close()
    conn.close()

    # Recalcular total de la venta
    Venta.recalcular_total(id_venta)

def obtener_por_venta(id_venta):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT d.id_detalle, p.nombre AS producto, d.cantidad, d.precio_unitario, d.subtotal
        FROM detalle_venta d
        INNER JOIN productos p ON d.id_producto = p.id_producto
        WHERE d.id_venta=%s
    """, (id_venta,))
    detalles = cursor.fetchall()
    cursor.close()
    conn.close()
    return detalles


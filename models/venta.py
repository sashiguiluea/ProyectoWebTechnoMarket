from Conexion.conexion import get_db_connection

class Venta:
    @staticmethod
    def obtener_todas():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT v.id_venta, v.fecha, v.total, v.estado,
                   c.nombre AS cliente
            FROM ventas v
            INNER JOIN clientes c ON v.id_cliente = c.id_cliente
        """)
        ventas = cursor.fetchall()
        cursor.close()
        conn.close()
        return ventas

    @staticmethod
    def obtener_por_id(id_venta):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM ventas WHERE id_venta=%s", (id_venta,))
        venta = cursor.fetchone()
        cursor.close()
        conn.close()
        return venta

    @staticmethod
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

    @staticmethod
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

    @staticmethod
    def eliminar(id_venta):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ventas WHERE id_venta=%s", (id_venta,))
        conn.commit()
        cursor.close()
        conn.close()

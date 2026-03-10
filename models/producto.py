from Conexion.conexion import get_db_connection

class Producto:
    def __init__(self, id_producto, nombre, descripcion, cantidad, precio, id_categoria):
        self.id_producto = id_producto
        self.nombre = nombre
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio = precio
        self.id_categoria = id_categoria

    @staticmethod
    def obtener_todos():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT p.*, c.nombre AS categoria FROM productos p JOIN categorias c ON p.id_categoria=c.id_categoria")
        productos = cursor.fetchall()
        cursor.close()
        conn.close()
        return productos

    @staticmethod
    def insertar(nombre, descripcion, cantidad, precio, id_categoria):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO productos (nombre, descripcion, cantidad, precio, id_categoria) VALUES (%s,%s,%s,%s,%s)",
                       (nombre, descripcion, cantidad, precio, id_categoria))
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def obtener_por_id(id_producto):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE id_producto=%s", (id_producto,))
        producto = cursor.fetchone()
        cursor.close()
        conn.close()
        return producto

    @staticmethod
    def actualizar(id_producto, nombre, descripcion, cantidad, precio, id_categoria):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE productos SET nombre=%s, descripcion=%s, cantidad=%s, precio=%s, id_categoria=%s WHERE id_producto=%s",
                       (nombre, descripcion, cantidad, precio, id_categoria, id_producto))
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def eliminar(id_producto):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productos WHERE id_producto=%s", (id_producto,))
        conn.commit()
        cursor.close()
        conn.close()

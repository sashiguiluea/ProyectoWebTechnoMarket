from Conexion.conexion import get_db_connection

class Categoria:
    @staticmethod
    def obtener_todas():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM categorias")
        categorias = cursor.fetchall()
        cursor.close()
        conn.close()
        return categorias

    @staticmethod
    def obtener_por_id(id_categoria):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM categorias WHERE id_categoria=%s", (id_categoria,))
        categoria = cursor.fetchone()
        cursor.close()
        conn.close()
        return categoria

    @staticmethod
    def insertar(nombre, marca):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO categorias (nombre, marca) VALUES (%s, %s)", (nombre, marca))
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def actualizar(id_categoria, nombre, marca):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE categorias SET nombre=%s, marca=%s WHERE id_categoria=%s", (nombre, marca, id_categoria))
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def eliminar(id_categoria):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM categorias WHERE id_categoria=%s", (id_categoria,))
        conn.commit()
        cursor.close()
        conn.close()

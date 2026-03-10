from Conexion.conexion import get_db_connection

class Cliente:
    @staticmethod
    def obtener_todos():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM clientes")
        clientes = cursor.fetchall()
        cursor.close()
        conn.close()
        return clientes

    @staticmethod
    def obtener_por_id(id_cliente):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM clientes WHERE id_cliente=%s", (id_cliente,))
        cliente = cursor.fetchone()
        cursor.close()
        conn.close()
        return cliente

    @staticmethod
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

    @staticmethod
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

    @staticmethod
    def eliminar(id_cliente):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clientes WHERE id_cliente=%s", (id_cliente,))
        conn.commit()
        cursor.close()
        conn.close()


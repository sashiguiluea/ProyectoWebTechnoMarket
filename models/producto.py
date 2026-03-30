# clase producto

class Producto:
    def __init__(self, id_producto, nombre, descripcion, cantidad, precio, id_categoria):
        self.id_producto = id_producto
        self.nombre = nombre
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio = precio
        self.id_categoria = id_categoria
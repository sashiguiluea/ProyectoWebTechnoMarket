# clase producto

class Producto:
    def __init__(self, id_producto=None, nombre='', descripcion='', cantidad=0, precio=0, id_categoria=None):
        self.id_producto = id_producto
        self.nombre = nombre
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio = precio
        self.id_categoria = id_categoria
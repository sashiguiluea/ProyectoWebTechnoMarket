# clase detalle de venta
class DetalleVenta:
    def __init__(self, id_detalle_venta, id_venta, id_producto, cantidad, precio_unitario):
        self.id_detalle_venta = id_detalle_venta
        self.id_venta = id_venta
        self.id_producto = id_producto
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario
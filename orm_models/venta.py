from extensions import db

class Venta(db.Model):
    __tablename__ = "ventas"

    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos_orm.id"), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Float, nullable=False)

    producto = db.relationship("ProductoORM", backref="ventas")

    def __repr__(self):
        return f"<Venta {self.id} - Producto {self.producto_id}>"
from extensions import db

class ProductoORM(db.Model):
    __tablename__ = "productos_orm"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    precio = db.Column(db.Float, nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"<ProductoORM {self.nombre}>"
from . import db

class Venta(db.Model):
    __tablename__ = "ventas"
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    total = db.Column(db.Float, nullable=False)

    cliente = db.relationship("Cliente", backref="ventas")

    def __repr__(self):
        return f"<Venta {self.id} - Total: {self.total}>"
import sqlite3
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional

DB_PATH = Path("instance/inventario.db")

# ===============================
# Clase Producto (POO + validaciones)
# ===============================
@dataclass
class Producto:
    id: int
    nombre: str
    cantidad: int
    precio: float

    def __post_init__(self):
        self.nombre = self.nombre.strip()
        if not self.nombre:
            raise ValueError("El nombre no puede estar vacío.")
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa.")
        if self.precio < 0:
            raise ValueError("El precio no puede ser negativo.")

    def to_tuple(self):
        return (self.id, self.nombre, self.cantidad, self.precio)

# ===============================
# Repositorio SQLite
# ===============================
class ProductoRepository:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._ensure_schema()

    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_schema(self):
        with self._conn() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY,
                    nombre TEXT NOT NULL UNIQUE,
                    cantidad INTEGER NOT NULL CHECK(cantidad >= 0),
                    precio REAL NOT NULL CHECK(precio >= 0)
                )
            """)

    def crear(self, p: Producto):
        with self._conn() as con:
            con.execute("INSERT INTO productos(id, nombre, cantidad, precio) VALUES(?,?,?,?)", p.to_tuple())

    def actualizar(self, p: Producto):
        with self._conn() as con:
            cur = con.execute("UPDATE productos SET nombre=?, cantidad=?, precio=? WHERE id=?",
                              (p.nombre, p.cantidad, p.precio, p.id))
            if cur.rowcount == 0:
                raise KeyError(f"No existe producto con ID {p.id}")

    def eliminar(self, id_: int):
        with self._conn() as con:
            cur = con.execute("DELETE FROM productos WHERE id=?", (id_,))
            if cur.rowcount == 0:
                raise KeyError(f"No existe producto con ID {id_}")

    def obtener(self, id_: int) -> Optional[Producto]:
        with self._conn() as con:
            row = con.execute("SELECT * FROM productos WHERE id=?", (id_,)).fetchone()
            if not row:
                return None
            return Producto(row["id"], row["nombre"], row["cantidad"], row["precio"])

    def listar(self) -> List[Producto]:
        with self._conn() as con:
            rows = con.execute("SELECT * FROM productos ORDER BY id").fetchall()
            return [Producto(r["id"], r["nombre"], r["cantidad"], r["precio"]) for r in rows]

    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        with self._conn() as con:
            rows = con.execute("SELECT * FROM productos WHERE nombre LIKE ? ORDER BY id", (f"%{nombre}%",)).fetchall()
            return [Producto(r["id"], r["nombre"], r["cantidad"], r["precio"]) for r in rows]

# ===============================
# Inventario en memoria (colecciones)
# ===============================
class Inventario:
    def __init__(self, repo: ProductoRepository):
        self.repo = repo
        self._items: Dict[int, Producto] = {}
        self._cargar_desde_bd()

    def _cargar_desde_bd(self):
        for p in self.repo.listar():
            self._items[p.id] = p

    def agregar_producto(self, p: Producto):
        if p.id in self._items:
            raise KeyError(f"Ya existe producto con ID {p.id}")
        self.repo.crear(p)
        self._items[p.id] = p

    def eliminar_producto(self, id_: int):
        if id_ not in self._items:
            raise KeyError(f"No existe producto con ID {id_}")
        self.repo.eliminar(id_)
        self._items.pop(id_)

    def actualizar_producto(self, p: Producto):
        if p.id not in self._items:
            raise KeyError(f"No existe producto con ID {p.id}")
        self.repo.actualizar(p)
        self._items[p.id] = p

    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        return [p for p in self._items.values() if nombre.lower() in p.nombre.lower()]

    def listar_todos(self) -> List[Producto]:
        return list(self._items.values())
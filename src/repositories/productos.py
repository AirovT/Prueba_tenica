from sqlalchemy.orm import Session
from sqlalchemy import select
from src.models import Producto

class ProductoRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, id_: int) -> Producto | None:
        return self.db.get(Producto, id_)

    def get_by_nombre(self, nombre: str) -> Producto | None:
        return self.db.execute(select(Producto).where(Producto.nombre == nombre)).scalar_one_or_none()

    def create(self, *, nombre: str, descripcion: str | None, precio, stock: int, categoria: str | None) -> Producto:
        obj = Producto(nombre=nombre, descripcion=descripcion, precio=precio, stock=stock, categoria=categoria)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: Producto, **fields) -> Producto:
        for k, v in fields.items():
            if v is not None:
                setattr(obj, k, v)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj: Producto) -> None:
        self.db.delete(obj)
        self.db.commit()

    def list(self, *, skip: int = 0, limit: int = 50, q: str | None = None, categoria: str | None = None):
        stmt = select(Producto)
        if q:
            stmt = stmt.where(Producto.nombre.ilike(f"%{q}%"))
        if categoria:
            stmt = stmt.where(Producto.categoria == categoria)
        stmt = stmt.order_by(Producto.id).offset(skip).limit(limit)
        return self.db.execute(stmt).scalars().all()

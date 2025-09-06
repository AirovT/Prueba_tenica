from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.repositories.productos import ProductoRepository
from src.schemas import ProductoIn, ProductoOut, ProductoUpdate

class ProductosService:
    def __init__(self, db: Session):
        self.repo = ProductoRepository(db)

    def create(self, payload: ProductoIn) -> ProductoOut:
        if self.repo.get_by_nombre(payload.nombre):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Producto ya existe")
        obj = self.repo.create(
            nombre=payload.nombre,
            descripcion=payload.descripcion,
            precio=payload.precio,
            stock=payload.stock,
            categoria=payload.categoria,
        )
        return ProductoOut.model_validate(obj)

    def get(self, id_: int) -> ProductoOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
        return ProductoOut.model_validate(obj)

    def list(self, *, skip: int, limit: int, q: str | None, categoria: str | None):
        objs = self.repo.list(skip=skip, limit=limit, q=q, categoria=categoria)
        return [ProductoOut.model_validate(o) for o in objs]

    def update(self, id_: int, payload: ProductoUpdate) -> ProductoOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
        if payload.nombre and payload.nombre != obj.nombre and self.repo.get_by_nombre(payload.nombre):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Producto ya existe")
        obj = self.repo.update(obj, **payload.model_dump())
        return ProductoOut.model_validate(obj)

    def delete(self, id_: int) -> None:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
        self.repo.delete(obj)

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from src.db import get_db
from src.schemas import ProductoIn, ProductoOut, ProductoUpdate
from src.services.productos_service import ProductosService

router = APIRouter(prefix="/productos", tags=["Productos"])

@router.post("", response_model=ProductoOut, status_code=status.HTTP_201_CREATED)
def create_producto(payload: ProductoIn, db: Session = Depends(get_db)):
    return ProductosService(db).create(payload)

@router.get("/{id_}", response_model=ProductoOut)
def get_producto(id_: int, db: Session = Depends(get_db)):
    return ProductosService(db).get(id_)

@router.get("", response_model=list[ProductoOut])
def list_productos(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    q: str | None = Query(None, description="Búsqueda por nombre (ILIKE)"),
    categoria: str | None = Query(None),
    db: Session = Depends(get_db),
):
    return ProductosService(db).list(skip=skip, limit=limit, q=q, categoria=categoria)

@router.patch("/{id_}", response_model=ProductoOut)
def update_producto(id_: int, payload: ProductoUpdate, db: Session = Depends(get_db)):
    return ProductosService(db).update(id_, payload)

@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def delete_producto(id_: int, db: Session = Depends(get_db)):
    ProductosService(db).delete(id_)
    return

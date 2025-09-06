from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from src.db import get_db
from src.schemas import VendedorIn, VendedorOut, VendedorUpdate
from src.services.vendedores_service import VendedoresService

router = APIRouter(prefix="/vendedores", tags=["Vendedores"])

@router.post("", response_model=VendedorOut, status_code=status.HTTP_201_CREATED)
def create_vendedor(payload: VendedorIn, db: Session = Depends(get_db)):
    return VendedoresService(db).create(payload)

@router.get("/{id_}", response_model=VendedorOut)
def get_vendedor(id_: int, db: Session = Depends(get_db)):
    return VendedoresService(db).get(id_)

@router.get("", response_model=list[VendedorOut])
def list_vendedores(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    q: str | None = Query(None, description="Búsqueda por nombre (ILIKE)"),
    db: Session = Depends(get_db),
):
    return VendedoresService(db).list(skip=skip, limit=limit, q=q)

@router.patch("/{id_}", response_model=VendedorOut)
def update_vendedor(id_: int, payload: VendedorUpdate, db: Session = Depends(get_db)):
    return VendedoresService(db).update(id_, payload)

@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vendedor(id_: int, db: Session = Depends(get_db)):
    VendedoresService(db).delete(id_)
    return

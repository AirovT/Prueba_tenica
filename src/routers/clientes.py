from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from src.db import get_db
from src.schemas import ClienteIn, ClienteOut, ClienteUpdate
from src.services.clientes_service import ClientesService

router = APIRouter(prefix="/clientes", tags=["Clientes"])

@router.post("", response_model=ClienteOut, status_code=201)
def create_cliente(payload: ClienteIn, db: Session = Depends(get_db)):
    return ClientesService(db).create(payload)

@router.get("/{id_}", response_model=ClienteOut)
def get_cliente(id_: int, db: Session = Depends(get_db)):
    return ClientesService(db).get(id_)

@router.get("", response_model=list[ClienteOut])
def list_clientes(
    q: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return ClientesService(db).list(q, skip, limit)

@router.patch("/{id_}", response_model=ClienteOut)
def update_cliente(id_: int, payload: ClienteUpdate, db: Session = Depends(get_db)):
    return ClientesService(db).update(id_, payload)

@router.delete("/{id_}", status_code=204)
def delete_cliente(id_: int, db: Session = Depends(get_db)):
    ClientesService(db).delete(id_)

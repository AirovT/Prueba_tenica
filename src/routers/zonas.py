from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from src.db import get_db
from src.schemas import ZonaIn, ZonaOut, ZonaUpdate
from src.services.zonas_service import ZonasService

router = APIRouter(prefix="/zonas", tags=["Zonas"])

@router.post("", response_model=ZonaOut, status_code=status.HTTP_201_CREATED)
def create_zona(payload: ZonaIn, db: Session = Depends(get_db)):
    return ZonasService(db).create(payload)

@router.get("/{id_}", response_model=ZonaOut)
def get_zona(id_: int, db: Session = Depends(get_db)):
    return ZonasService(db).get(id_)

@router.get("", response_model=list[ZonaOut])
def list_zonas(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    q: str | None = Query(None, description="Búsqueda por nombre_zona (ILIKE)"),
    db: Session = Depends(get_db),
):
    return ZonasService(db).list(skip=skip, limit=limit, q=q)

@router.patch("/{id_}", response_model=ZonaOut)
def update_zona(id_: int, payload: ZonaUpdate, db: Session = Depends(get_db)):
    return ZonasService(db).update(id_, payload)

@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zona(id_: int, db: Session = Depends(get_db)):
    ZonasService(db).delete(id_)
    return

from datetime import date
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from src.db import get_db
from src.schemas import VentaIn, VentaOut
from src.services.ventas_service import VentasService
from src.models import DetalleVenta, Venta 
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/ventas", tags=["Ventas"])

@router.post("", response_model=VentaOut, status_code=status.HTTP_201_CREATED)
def create_venta(payload: VentaIn, db: Session = Depends(get_db)):
    return VentasService(db).create(payload)

@router.get("/{id_}", response_model=VentaOut)
def get_venta(id_: int, db: Session = Depends(get_db)):
    return VentasService(db).get(id_)

@router.get("", response_model=list[VentaOut])
def list_ventas(
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    id_cliente: int | None = Query(None),
    id_vendedor: int | None = Query(None),
    id_zona: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    svc = VentasService(db)
    return svc.list(
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        id_cliente=id_cliente,
        id_vendedor=id_vendedor,
        id_zona=id_zona,
        skip=skip,
        limit=limit,
    )

@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def delete_venta(id_: int, db: Session = Depends(get_db)):
    VentasService(db).delete(id_)
    return


@router.post("/eliminar/{id_venta}")
async def eliminar_venta_ui(id_venta: int, db: Session = Depends(get_db)):
    try:

        db.query(DetalleVenta).filter(DetalleVenta.id_venta == id_venta).delete()
        db.query(Venta).filter(Venta.id == id_venta).delete()
        db.commit()
        
        return RedirectResponse(url="/ui/ventas?success=eliminada", status_code=303)
    except Exception as e:
        db.rollback()
        print(f"Error eliminando venta: {e}")
        return RedirectResponse(url="/ui/ventas?error=eliminacion", status_code=303)
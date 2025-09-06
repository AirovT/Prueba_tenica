from typing import List  
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from src.models import Venta, DetalleVenta

class VentasRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, id_: int):
        stmt = (
            select(Venta)
            .options(selectinload(Venta.detalles))
            .where(Venta.id == id_)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list(self, skip: int = 0, limit: int = 100, **filters):

        query = self.db.query(Venta)
        if 'fecha_desde' in filters and filters['fecha_desde']:
            query = query.filter(Venta.fecha >= filters['fecha_desde'])
        if 'fecha_hasta' in filters and filters['fecha_hasta']:
            query = query.filter(Venta.fecha <= filters['fecha_hasta'])
        if 'id_cliente' in filters and filters['id_cliente']:
            query = query.filter(Venta.id_cliente == filters['id_cliente'])
        if 'id_vendedor' in filters and filters['id_vendedor']:
            query = query.filter(Venta.id_vendedor == filters['id_vendedor'])
        if 'id_zona' in filters and filters['id_zona']:
            query = query.filter(Venta.id_zona == filters['id_zona'])
        
        ventas = query.offset(skip).limit(limit).all()
        total = query.count()
        
        return ventas, total

    def create(self, venta: Venta, detalles: List[DetalleVenta]):  
        self.db.add(venta)
        self.db.flush()  
        for d in detalles:
            d.id_venta = venta.id
            self.db.add(d)
        self.db.flush()
        venta.monto_total = sum(d.cantidad * d.precio_unitario for d in detalles)
        self.db.commit()
        self.db.refresh(venta)
        return venta
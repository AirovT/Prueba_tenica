from decimal import Decimal
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.models import Venta, DetalleVenta, Cliente, Vendedor, Zona, Producto
from src.repositories.ventas import VentasRepository
from src.schemas import VentaIn, VentaOut, DetalleVentaIn

class VentasService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = VentasRepository(db)

    def _ensure_fk(self, model, id_: int, not_found: str):
        obj = self.db.get(model, id_)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=not_found)
        return obj

    def create(self, payload: VentaIn) -> VentaOut:
        # Validar FKs
        self._ensure_fk(Cliente, payload.id_cliente, "Cliente no encontrado")
        self._ensure_fk(Vendedor, payload.id_vendedor, "Vendedor no encontrado")
        self._ensure_fk(Zona, payload.id_zona, "Zona no encontrada")
        

        if not payload.detalles:
            raise HTTPException(status_code=422, detail="La venta debe tener al menos un detalle")

        venta = Venta(
            id_cliente=payload.id_cliente,
            id_vendedor=payload.id_vendedor,
            id_zona=payload.id_zona,
            fecha=payload.fecha,  
            monto_total=Decimal("0.00"),
        )
        self.db.add(venta)
        self.db.flush()  

        total = Decimal("0.00")
        for d in payload.detalles:
            prod = self._ensure_fk(Producto, d.id_producto, f"Producto {d.id_producto} no encontrado")
            subtotal = Decimal(d.cantidad) * Decimal(d.precio_unitario)
            det = DetalleVenta(
                id_venta=venta.id,
                id_producto=prod.id,
                cantidad=int(d.cantidad),
                precio_unitario=Decimal(d.precio_unitario),
                subtotal=subtotal,
            )
            self.db.add(det)
            total += subtotal

        venta.monto_total = total
        self.db.add(venta)
        self.db.commit()
        self.db.refresh(venta)
        return VentaOut.model_validate(self.repo.get(venta.id))

    def get(self, id_: int) -> VentaOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Venta no encontrada")
        return VentaOut.model_validate(obj)

    def update(self, venta_id: int, payload: dict) -> VentaOut:

        venta = self.get(venta_id)
        if not venta:
            raise HTTPException(status_code=404, detail="Venta no encontrada")

        self._ensure_fk(Cliente, payload["id_cliente"], "Cliente no encontrado")
        self._ensure_fk(Vendedor, payload["id_vendedor"], "Vendedor no encontrado")
        self._ensure_fk(Zona, payload["id_zona"], "Zona no encontrada")
        
        if not payload["detalles"]:
            raise HTTPException(status_code=422, detail="La venta debe tener al menos un detalle")
        
        venta.id_cliente = payload["id_cliente"]
        venta.id_vendedor = payload["id_vendedor"]
        venta.id_zona = payload["id_zona"]
        
        for detalle in venta.detalles:
            self.db.delete(detalle)
        
        total = Decimal("0.00")
        for d in payload["detalles"]:
            prod = self._ensure_fk(Producto, d["id_producto"], f"Producto {d['id_producto']} no encontrado")
            subtotal = Decimal(d["cantidad"]) * Decimal(d["precio_unitario"])
            det = DetalleVenta(
                id_venta=venta.id,
                id_producto=prod.id,
                cantidad=int(d["cantidad"]),
                precio_unitario=Decimal(d["precio_unitario"]),
                subtotal=subtotal,
            )
            self.db.add(det)
            total += subtotal
        
        venta.monto_total = total
        self.db.commit()
        self.db.refresh(venta)
        return VentaOut.model_validate(self.repo.get(venta.id))

    def delete(self, venta_id: int) -> None:
        venta = self.get(venta_id)
        if not venta:
            raise HTTPException(status_code=404, detail="Venta no encontrada")
        
        for detalle in venta.detalles:
            self.db.delete(detalle)
        
        self.db.delete(venta)
        self.db.commit()

    def list(self, **filters):
        ventas, total = self.repo.list(**filters)
        return [VentaOut.model_validate(venta) for venta in ventas]

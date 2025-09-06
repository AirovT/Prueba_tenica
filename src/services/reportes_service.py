from datetime import date
from typing import Optional

from sqlalchemy.orm import Session
from src.repositories.reportes import ReportesRepository
from src.schemas import (
    RZonaTopPorVendedorOut,
    RZonasSinVentasOut,
    RVendedoresSinVentasOut,
    RVentasClienteAnualOut,
)

class ReportesService:
    def __init__(self, db: Session):
        self.repo = ReportesRepository(db)

    def zonas_top_por_vendedor(self, top_n: int, fecha_desde: Optional[date], fecha_hasta: Optional[date]):
        rows = self.repo.zonas_top_por_vendedor(top_n=top_n, fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
        return [RZonaTopPorVendedorOut(
            id_vendedor=r.id_vendedor,
            vendedor=r.vendedor,
            id_zona=r.id_zona,
            zona=r.zona,
            cantidad_ventas=r.cantidad_ventas
        ) for r in rows]

    def zonas_sin_ventas(self, fecha_desde: date, fecha_hasta: date):
        rows = self.repo.zonas_sin_ventas(fecha_desde, fecha_hasta)
        return [RZonasSinVentasOut(id_zona=r.id_zona, zona=r.zona) for r in rows]

    def vendedores_sin_ventas(self, fecha_desde: date, fecha_hasta: date):
        rows = self.repo.vendedores_sin_ventas(fecha_desde, fecha_hasta)
        return [RVendedoresSinVentasOut(id_vendedor=r.id_vendedor, vendedor=r.vendedor) for r in rows]

    def ventas_cliente_anual(self):
        rows = self.repo.ventas_cliente_anual()
        return [RVentasClienteAnualOut(
            id_cliente=r.id_cliente,
            cliente=r.cliente,
            id_zona=r.id_zona,
            zona=r.zona,
            ventas_2020=r.ventas_2020,
            ventas_2021=r.ventas_2021,
            ventas_2022=r.ventas_2022,
            ventas_2023=r.ventas_2023,
        ) for r in rows]

    def vendedores_sin_ventas(self, fecha_desde: date, fecha_hasta: date):
        return self.repo.vendedores_sin_ventas(fecha_desde, fecha_hasta)

    def ventas_por_cliente_por_anio(self):
        return self.repo.ventas_por_cliente_por_anio()
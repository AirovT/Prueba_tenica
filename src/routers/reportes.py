from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from src.db import get_db
from src.services.reportes_service import ReportesService
from src.schemas import (
    RZonaTopPorVendedorOut,
    RZonasSinVentasOut,
    RVendedoresSinVentasOut,
    RVentasClienteAnualOut,
)

router = APIRouter(prefix="/reportes", tags=["Reportes"])

# 1) Zonas TOP por vendedor (top_n=1 por defecto)
@router.get("/Zona-MayorVentas-porVendedor", response_model=list[RZonaTopPorVendedorOut])
def zonas_top_por_vendedor(
    top_n: int = Query(1, ge=1, le=10),
    fecha_desde: date | None = Query(..., description="YYYY-MM-DD"),
    fecha_hasta: date | None = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    return ReportesService(db).zonas_top_por_vendedor(top_n, fecha_desde, fecha_hasta)

# 2) Zonas sin ventas en un intervalo
@router.get("/zonas-sin-ventas", response_model=list[RZonasSinVentasOut])
def zonas_sin_ventas(
    fecha_desde: date = Query(..., description="YYYY-MM-DD"),
    fecha_hasta: date = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    return ReportesService(db).zonas_sin_ventas(fecha_desde, fecha_hasta)

@router.get("/vendedores-sin-ventas", response_model=List[RVendedoresSinVentasOut])
def vendedores_sin_ventas(
    fecha_desde: date = Query(..., description="(YYYY-MM-DD)"),
    fecha_hasta: date = Query(..., description="(YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """
    Devuelve vendedores que NO tienen ventas en [fecha_desde, fecha_hasta]
    """
    return ReportesService(db).vendedores_sin_ventas(fecha_desde, fecha_hasta)

@router.get("/ventas-por-cliente-por-año", response_model=List[RVentasClienteAnualOut])
def ventas_por_cliente_por_anio(
    db: Session = Depends(get_db),
):
    """
    Devuelve filas: id_cliente, cliente, id_zona, zona,
    ventas_2020, ventas_2021, ventas_2022, ventas_2023
    """
    return ReportesService(db).ventas_por_cliente_por_anio()

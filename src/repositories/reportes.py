
from datetime import datetime, date
from typing import Optional

from sqlalchemy import select, func, and_, case, extract, exists
from sqlalchemy.orm import Session

from src.models import Venta, Zona, Vendedor, Cliente


class ReportesRepository:
    def __init__(self, db: Session):
        self.db = db

    def zonas_top_por_vendedor(
        self,
        top_n: int = 1,
        fecha_desde: Optional[date] = None,
        fecha_hasta: Optional[date] = None,
    ):
        conds = []
        if fecha_desde:
            conds.append(Venta.fecha >= datetime.combine(fecha_desde, datetime.min.time()))
        if fecha_hasta:
            conds.append(Venta.fecha <= datetime.combine(fecha_hasta, datetime.max.time()))
        agg = (
            select(
                Vendedor.id.label("id_vendedor"),
                Vendedor.nombre.label("vendedor"),
                Zona.id.label("id_zona"),
                Zona.nombre_zona.label("zona"),
                func.count(Venta.id).label("cantidad_ventas"),
            )
            .select_from(Venta)
            .join(Vendedor, Vendedor.id == Venta.id_vendedor)
            .join(Zona, Zona.id == Venta.id_zona)
        )
        if conds:
            agg = agg.where(and_(*conds))
        agg = agg.group_by(
            Vendedor.id, Vendedor.nombre,
            Zona.id, Zona.nombre_zona
        ).subquery("agg")
        ranked = select(
            agg.c.id_vendedor,
            agg.c.vendedor,
            agg.c.id_zona,
            agg.c.zona,
            agg.c.cantidad_ventas,
            func.row_number().over(
                partition_by=agg.c.id_vendedor,
                order_by=agg.c.cantidad_ventas.desc()
            ).label("rn"),
        ).subquery("ranked")

        stmt = (
            select(
                ranked.c.id_vendedor,
                ranked.c.vendedor,
                ranked.c.id_zona,
                ranked.c.zona,
                ranked.c.cantidad_ventas,
            )
            .where(ranked.c.rn <= top_n)
            .order_by(ranked.c.id_vendedor, ranked.c.cantidad_ventas.desc())
        )

        return self.db.execute(stmt).all()

    def zonas_sin_ventas(self, fecha_desde: date, fecha_hasta: date):
        ventas_sub = (
            select(Venta.id_zona)
            .where(
                Venta.fecha >= datetime.combine(fecha_desde, datetime.min.time()),
                Venta.fecha <= datetime.combine(fecha_hasta, datetime.max.time()),
            )
            .distinct()
        ).subquery()

        stmt = (
            select(Zona.id.label("id_zona"), Zona.nombre_zona.label("zona"))
            .select_from(Zona)
            .outerjoin(ventas_sub, ventas_sub.c.id_zona == Zona.id)
            .where(ventas_sub.c.id_zona.is_(None))
            .order_by(Zona.id)
        )
        return self.db.execute(stmt).all()

    def vendedores_sin_ventas(self, fecha_desde: datetime, fecha_hasta: datetime):
        """
        Devuelve vendedores que NO tienen ventas en el rango [fecha_desde, fecha_hasta].
        Mapea a RVendedoresSinVentasOut (id_vendedor, vendedor).
        """
        subq = (
            select(Venta.id)
            .where(
                Venta.id_vendedor == Vendedor.id,
                Venta.fecha >= fecha_desde,
                Venta.fecha <= fecha_hasta,
            )
            .limit(1)
        )

        stmt = (
            select(
                Vendedor.id.label("id_vendedor"),
                Vendedor.nombre.label("vendedor"),
            )
            .where(~exists(subq))
            .order_by(Vendedor.nombre.asc())
        )
        rows = self.db.execute(stmt).all()
        return [dict(r._mapping) for r in rows]

    def ventas_por_cliente_por_anio(self):
        """
        Tabla pivot por cliente+zona con sumas por año (2020..2023).
        Mapea a RVentasClienteAnualOut (id_cliente, cliente, id_zona, zona, ventas_20xx).
        """
        y2020 = func.sum(case((extract("year", Venta.fecha) == 2020, Venta.monto_total), else_=0))
        y2021 = func.sum(case((extract("year", Venta.fecha) == 2021, Venta.monto_total), else_=0))
        y2022 = func.sum(case((extract("year", Venta.fecha) == 2022, Venta.monto_total), else_=0))
        y2023 = func.sum(case((extract("year", Venta.fecha) == 2023, Venta.monto_total), else_=0))

        stmt = (
            select(
                Cliente.id.label("id_cliente"),
                Cliente.nombre.label("cliente"),
                Zona.id.label("id_zona"),
                Zona.nombre_zona.label("zona"),
                y2020.label("ventas_2020"),
                y2021.label("ventas_2021"),
                y2022.label("ventas_2022"),
                y2023.label("ventas_2023"),
            )
            .join(Venta, Venta.id_cliente == Cliente.id)
            .join(Zona, Zona.id == Venta.id_zona)
            .group_by(Cliente.id, Cliente.nombre, Zona.id, Zona.nombre_zona)
            .order_by(Cliente.nombre.asc(), Zona.nombre_zona.asc())
        )

        rows = self.db.execute(stmt).all()
        out = []
        for r in rows:
            m = r._mapping
            out.append({
                "id_cliente": m["id_cliente"],
                "cliente": m["cliente"],
                "id_zona": m["id_zona"],
                "zona": m["zona"],
                "ventas_2020": m["ventas_2020"] or 0,
                "ventas_2021": m["ventas_2021"] or 0,
                "ventas_2022": m["ventas_2022"] or 0,
                "ventas_2023": m["ventas_2023"] or 0,
            })
        return out

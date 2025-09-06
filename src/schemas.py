# src/schemas.py
from typing import Optional

from pydantic import BaseModel, Field
from pydantic.types import condecimal, conint
from typing import List
from datetime import datetime, date
from pydantic import BaseModel, Field, conint, condecimal
from decimal import Decimal

# ---- (Legacy) Item: puedes borrar si ya no lo usas ----
class ItemIn(BaseModel):
    name: str


class ItemOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# ---- Clientes ----
class ClienteIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    email: Optional[str] = None
    telefono: Optional[str] = Field(default=None, max_length=50)
    direccion: Optional[str] = Field(default=None, max_length=200)

class ClienteUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=120)
    email: Optional[str] = None
    telefono: Optional[str] = Field(default=None, max_length=50)
    direccion: Optional[str] = Field(default=None, max_length=200)

class ClienteOut(ClienteIn):
    id: int

    class Config:
        from_attributes = True


# ---- Zonas ----
class ZonaIn(BaseModel):
    nombre_zona: str = Field(min_length=1, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=250)


class ZonaUpdate(BaseModel):
    nombre_zona: Optional[str] = Field(default=None, min_length=1, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=250)


class ZonaOut(ZonaIn):
    id: int

    class Config:
        from_attributes = True


# ---- Vendedores ----
class VendedorIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    email: Optional[str] = None

class VendedorUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=120)
    email: Optional[str] = None


class VendedorOut(VendedorIn):
    id: int

    class Config:
        from_attributes = True


# ---- Productos ----
class ProductoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=250)
    precio: condecimal(ge=0, max_digits=12, decimal_places=2)
    stock: conint(ge=0) = 0
    categoria: Optional[str] = Field(default=None, max_length=80)


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=250)
    precio: Optional[condecimal(ge=0, max_digits=12, decimal_places=2)] = None
    stock: Optional[conint(ge=0)] = None
    categoria: Optional[str] = Field(default=None, max_length=80)


class ProductoOut(ProductoIn):
    id: int

    class Config:
        from_attributes = True

class DetalleVentaIn(BaseModel):
    id_producto: int
    cantidad: conint(ge=1)
    precio_unitario: condecimal(ge=0, max_digits=12, decimal_places=2)

class DetalleVentaOut(DetalleVentaIn):
    id: int
    subtotal: condecimal(ge=0, max_digits=12, decimal_places=2)
    class Config:
        from_attributes = True

# ---- Venta ----
class VentaIn(BaseModel):
    id_cliente: int
    id_vendedor: int
    id_zona: int
    fecha: datetime | None = None  # si no viene, server_default NOW()
    detalles: List[DetalleVentaIn]

class VentaOut(BaseModel):
    id: int
    id_cliente: int
    id_vendedor: int
    id_zona: int
    fecha: datetime
    monto_total: condecimal(ge=0, max_digits=12, decimal_places=2)
    detalles: List[DetalleVentaOut]
    class Config:
        from_attributes = True

# filtros de lista
class VentaFilter(BaseModel):
    fecha_desde: date | None = None
    fecha_hasta: date | None = None
    id_cliente: int | None = None
    id_vendedor: int | None = None
    id_zona: int | None = None

# 1) Zonas top por vendedor
class RZonaTopPorVendedorOut(BaseModel):
    id_vendedor: int
    vendedor: str
    id_zona: int
    zona: str
    cantidad_ventas: int

# 2) Zonas sin ventas en rango
class RZonasSinVentasOut(BaseModel):
    id_zona: int
    zona: str

# 3) Vendedores sin ventas en rango
class RVendedoresSinVentasOut(BaseModel):
    id_vendedor: int
    vendedor: str

# 4) Ventas por cliente con columnas 2020–2023 (por cliente+zona)
class RVentasClienteAnualOut(BaseModel):
    id_cliente: int
    cliente: str
    id_zona: int
    zona: str
    ventas_2020: Decimal
    ventas_2021: Decimal
    ventas_2022: Decimal
    ventas_2023: Decimal
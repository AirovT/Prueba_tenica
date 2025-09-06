from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, ForeignKey, func, UniqueConstraint
)
from sqlalchemy.orm import relationship
from .db import Base



class Cliente(Base):
    __tablename__ = "clientes"
    id = Column("id_cliente", Integer, primary_key=True, index=True)
    nombre = Column(String(120), nullable=False)
    email = Column(String(150), nullable=True, unique=True)
    telefono = Column(String(50), nullable=True)
    direccion = Column(String(200), nullable=True)

    ventas = relationship("Venta", back_populates="cliente")

class Zona(Base):
    __tablename__ = "zonas"
    id = Column("id_zona", Integer, primary_key=True, index=True)
    nombre_zona = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(250), nullable=True)

    ventas = relationship("Venta", back_populates="zona")

class Vendedor(Base):
    __tablename__ = "vendedores"
    id = Column("id_vendedor", Integer, primary_key=True, index=True)
    nombre = Column(String(120), nullable=False)
    email = Column(String(150), nullable=True, unique=True)

    ventas = relationship("Venta", back_populates="vendedor")

class Producto(Base):
    __tablename__ = "productos"
    id = Column("id_producto", Integer, primary_key=True, index=True)
    nombre = Column(String(120), nullable=False)
    descripcion = Column(String(250), nullable=True)
    precio = Column(Numeric(12, 2), nullable=False, default=0)
    stock = Column(Integer, nullable=False, default=0)
    categoria = Column(String(80), nullable=True)

    detalles = relationship("DetalleVenta", back_populates="producto")

# ---- Movimientos ----

class Venta(Base):
    __tablename__ = "ventas"
    id = Column("id_venta", Integer, primary_key=True, index=True)
    id_cliente = Column(Integer, ForeignKey("clientes.id_cliente", ondelete="RESTRICT"), nullable=False, index=True)
    id_vendedor = Column(Integer, ForeignKey("vendedores.id_vendedor", ondelete="RESTRICT"), nullable=False, index=True)
    id_zona = Column(Integer, ForeignKey("zonas.id_zona", ondelete="RESTRICT"), nullable=False, index=True)

    fecha = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    monto_total = Column(Numeric(12, 2), nullable=False, default=0)

    cliente = relationship("Cliente", back_populates="ventas")
    vendedor = relationship("Vendedor", back_populates="ventas")
    zona = relationship("Zona", back_populates="ventas")
    detalles = relationship("DetalleVenta", back_populates="venta", cascade="all, delete-orphan")

class DetalleVenta(Base):
    __tablename__ = "detalle_ventas"
    id = Column("id_detalle_venta", Integer, primary_key=True, index=True)
    id_venta = Column(Integer, ForeignKey("ventas.id_venta", ondelete="CASCADE"), nullable=False, index=True)
    id_producto = Column(Integer, ForeignKey("productos.id_producto", ondelete="RESTRICT"), nullable=False, index=True)
    cantidad = Column(Integer, nullable=False, default=1)
    precio_unitario = Column(Numeric(12, 2), nullable=False, default=0)
    subtotal = Column(Numeric(12, 2), nullable=False, default=0)

    venta = relationship("Venta", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles")

    __table_args__ = (
        UniqueConstraint("id_venta", "id_producto", name="uq_detalle_venta_producto"),
    )

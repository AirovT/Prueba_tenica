# scripts/seed.py
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from src.models import Cliente, Zona, Vendedor, Producto, Venta, DetalleVenta

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://app:app@localhost:5432/appdb")
engine = create_engine(DATABASE_URL, future=True)

def get_or_create(db: Session, model, defaults: dict | None = None, **unique_by):
    """Busca por campos únicos y crea si no existe."""
    stmt = select(model).filter_by(**unique_by)
    obj = db.execute(stmt).scalar_one_or_none()
    if obj:
        return obj, False
    data = dict(unique_by)
    if defaults:
        data.update(defaults)
    obj = model(**data)
    db.add(obj)
    db.flush()  # asigna IDs sin cerrar la transacción
    return obj, True

def main():
    with Session(engine) as db:
        # --- Catálogos ---
        norte, _ = get_or_create(db, Zona, nombre_zona="Norte")
        sur, _   = get_or_create(db, Zona, nombre_zona="Sur")
        centro, _= get_or_create(db, Zona, nombre_zona="Centro")

        ana, _   = get_or_create(db, Vendedor, nombre="Ana")
        luis, _  = get_or_create(db, Vendedor, nombre="Luis")
        marta, _ = get_or_create(db, Vendedor, nombre="Marta")

        cli_a, _ = get_or_create(db, Cliente, nombre="Cliente A")
        cli_b, _ = get_or_create(db, Cliente, nombre="Cliente B")

        prod1, _ = get_or_create(db, Producto, nombre="Prod 1", defaults={"precio": 10, "stock": 100})
        prod2, _ = get_or_create(db, Producto, nombre="Prod 2", defaults={"precio": 20, "stock": 50})

        # --- Ventas (crea solo si no existe una venta "similar" en misma fecha y actor) ---
        # Criterio simple para ejemplo: misma terna (cliente, vendedor, zona) y mismo monto_total.
        def venta_exists(c_id, v_id, z_id, monto):
            stmt = select(Venta).where(
                Venta.id_cliente == c_id,
                Venta.id_vendedor == v_id,
                Venta.id_zona == z_id,
                Venta.monto_total == monto,
            )
            return db.execute(stmt).scalar_one_or_none()

        v1 = venta_exists(cli_a.id, ana.id, norte.id, 30)
        if not v1:
            v1 = Venta(id_cliente=cli_a.id, id_vendedor=ana.id, id_zona=norte.id, monto_total=30)
            db.add(v1)
            db.flush()
            db.add_all([
                DetalleVenta(id_venta=v1.id, id_producto=prod1.id, cantidad=2, precio_unitario=10, subtotal=20),
                DetalleVenta(id_venta=v1.id, id_producto=prod2.id, cantidad=1, precio_unitario=10, subtotal=10),
            ])

        v2 = venta_exists(cli_b.id, ana.id, norte.id, 20)
        if not v2:
            v2 = Venta(id_cliente=cli_b.id, id_vendedor=ana.id, id_zona=norte.id, monto_total=20)
            db.add(v2)
            db.flush()
            db.add(DetalleVenta(id_venta=v2.id, id_producto=prod2.id, cantidad=1, precio_unitario=20, subtotal=20))

        v3 = venta_exists(cli_a.id, luis.id, sur.id, 20)
        if not v3:
            v3 = Venta(id_cliente=cli_a.id, id_vendedor=luis.id, id_zona=sur.id, monto_total=20)
            db.add(v3)
            db.flush()
            db.add(DetalleVenta(id_venta=v3.id, id_producto=prod1.id, cantidad=2, precio_unitario=10, subtotal=20))

        db.commit()
        print("Seed idempotente aplicado OK.")

if __name__ == "__main__":
    main()

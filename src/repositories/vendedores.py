# src/repositories/vendedores.py
from sqlalchemy import select
from sqlalchemy.orm import Session
from src.models import Vendedor

class VendedoresRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, id_: int):
        return self.db.get(Vendedor, id_)

    def get_by_email(self, email: str):
        return self.db.execute(
            select(Vendedor).where(Vendedor.email == email)
        ).scalar_one_or_none()

    def list(self):
        return self.db.execute(select(Vendedor)).scalars().all()

    def create(self, obj: Vendedor):
        self.db.add(obj)
        self.db.flush()
        self.db.commit()     
        self.db.refresh(obj)
        return obj

    def delete(self, obj: Vendedor):
        self.db.delete(obj)
        self.db.commit()
